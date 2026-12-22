"""Run from a trusted release to check a skill directory against that release."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

MANIFEST = Path(__file__).resolve().with_name("skill-files.json")


def inventory(root):
    if not root.is_dir() or root.is_symlink():
        raise ValueError
    actual = {}

    def visit(directory):
        for path in directory.iterdir():
            if path.is_symlink():
                raise ValueError
            if path.is_dir():
                visit(path)
            elif path.is_file() and path.stat().st_size <= 2**20:
                actual[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
            else:
                raise ValueError
    visit(root)
    return actual


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("skill", type=Path)
    args = p.parse_args()
    try:
        approved = json.loads(MANIFEST.read_text(encoding="utf-8"))
        if not approved or inventory(args.skill) != approved:
            raise ValueError
    except (ValueError, OSError, RecursionError):
        print("Integrity check failed. Use a clean trusted copy.", file=sys.stderr)
        return 2
    print("All skill files match the reference manifest.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
