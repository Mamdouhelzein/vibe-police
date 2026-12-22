"""Run a small, selected Python unittest fixture in a disposable local container."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile

MAX_BYTES = 2 * 1024 * 1024
# Input crosses into the container as JSON, never as host mounts or shell text.
BOOT = """
import json, os, pathlib, sys, unittest
os.chdir('/tmp')
for name, text in json.load(sys.stdin).items():
    path = pathlib.Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
sys.path.insert(0, '/tmp')
suite = unittest.defaultTestLoader.discover('/tmp')
result = unittest.TextTestRunner().run(suite)
sys.exit(0 if result.testsRun and result.wasSuccessful() and not result.skipped else 1)
"""


def fixture(root, names):
    if not root.is_absolute() or root.is_symlink() or not root.is_dir():
        raise ValueError
    if not 1 <= len(names) <= 100:
        raise ValueError
    payload = {}
    total = 0
    for name in names:
        if (not re.fullmatch(r"(?:[a-zA-Z_]\w*/)*[a-zA-Z_]\w*\.py", name, re.ASCII)
                or name in payload or len(name) > 250):
            raise ValueError
        path = root
        for part in name.split("/"):
            path = path / part
            if path.is_symlink():
                raise ValueError
        if not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError
        with path.open("rb") as src:
            raw = src.read(MAX_BYTES - total + 1)
        total += len(raw)
        if total > MAX_BYTES:
            raise ValueError
        payload[name] = raw.decode("utf-8")
    return json.dumps(payload).encode("ascii")


def command(docker, config, image, name):
    if not re.fullmatch(r"docker\.io/library/python@sha256:[0-9a-f]{64}", image):
        raise ValueError
    return [docker, "--config", config, "--host", "unix:///var/run/docker.sock",
            "run", "--name", name, "--rm", "--pull=never", "--network=none",
            "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
            "--user=65534:65534", "--pids-limit=48", "--cpus=1", "--memory=256m",
            "--memory-swap=256m", "--ulimit", "nofile=128:128", "--log-driver=none",
            "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=32m,mode=1777",
            "--ipc=none", "--entrypoint", "/usr/local/bin/python3", "-i",
            image, "-I", "-S", "-B", "-c", BOOT]


def run(docker, image, payload):
    if not Path(docker).is_absolute() or not os.access(docker, os.X_OK):
        raise ValueError
    name = "vp-" + secrets.token_hex(16)
    with tempfile.TemporaryDirectory() as folder:
        cmd = command(docker, folder, image, name)
        opts = dict(cwd=folder, env={"HOME": folder, "PATH": os.defpath},
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            result = subprocess.run(cmd, input=payload, timeout=60, **opts)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            try:
                cleanup = subprocess.run(cmd[:5] + ["rm", "-f", name],
                                         stdin=subprocess.DEVNULL, timeout=10, **opts)
                if cleanup.returncode:
                    print("Check cleanup of " + name, file=sys.stderr)
            except (OSError, subprocess.TimeoutExpired):
                print("Check cleanup of " + name, file=sys.stderr)
            return 2
    return 0 if result.returncode == 0 else 1 if result.returncode == 1 else 2


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--docker", required=True, help="trusted absolute Docker executable")
    p.add_argument("--image", required=True, help="approved local official Python image by digest")
    p.add_argument("--root", type=Path, required=True, help="absolute synthetic fixture folder")
    p.add_argument("files", nargs="+", help="selected relative Python file names")
    a = p.parse_args()
    try:
        status = run(a.docker, a.image, fixture(a.root, a.files))
    except (OSError, ValueError, RecursionError):
        status = 2
    print(("Sandbox reported success. Independently verify the behavior.",
           "Sandbox failed or tests were missing or skipped.",
           "Sandbox blocked or interrupted. No host fallback.")[status])
    return status


if __name__ == "__main__":
    sys.exit(main())
