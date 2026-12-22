"""Offline compatibility and synthetic-policy regressions for both clients."""
from contextlib import redirect_stdout
from importlib import import_module
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "vibe-police"
SCENARIOS = ROOT / "tests" / "access_checkout"


class ClientTests(unittest.TestCase):
    def test_plugin_inventory(self):
        folder = ROOT / ".claude-plugin"
        plugin = json.loads((folder / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((folder / "marketplace.json").read_text(encoding="utf-8"))
        entry, = market["plugins"]
        self.assertEqual((ROOT / entry["source"]).resolve(), ROOT)
        self.assertEqual(entry["name"], plugin["name"])
        self.assertEqual(plugin["name"], SKILL.name)
        self.assertFalse({"hooks", "mcpServers", "lspServers"} & plugin.keys())
        docs = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f'{plugin["name"]}@{market["name"]}', docs)
        self.assertIn(f'/{plugin["name"]}:{SKILL.name}', docs)

    def test_installed_helpers_from_project_root(self):
        for location in (".agents", ".claude"):
            with self.subTest(location=location), tempfile.TemporaryDirectory(prefix="Client test ") as d:
                project = Path(d)
                installed = project / location / "skills" / SKILL.name
                shutil.copytree(SKILL, installed)
                runner = [sys.executable, "-I", "-S", "-B"]
                subprocess.run(runner + [ROOT / "tools/verify_install.py", installed],
                               cwd=project, check=True, capture_output=True, timeout=10)
                result = subprocess.check_output(
                    runner + [installed / "scripts/coverage.py", "init"], cwd=project, timeout=10)
                self.assertEqual(len(json.loads(result)["controls"]), 80)


class ScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(SCENARIOS))
        cls.addClassCleanup(sys.path.remove, str(SCENARIOS))
        cls.suite = import_module("acceptance")
        cls.recheck = import_module("recheck")

    def test_access_and_checkout(self):
        before = self.suite.evaluate(SCENARIOS / "before")
        after = self.suite.evaluate(SCENARIOS / "after")
        self.assertEqual(len(after), 196)
        self.assertEqual(sum(c["passed"] for c in before), 109)
        self.assertEqual({c["group"] for c in before if not c["passed"]}, set(range(1, 11)))
        for old, new in zip(before, after, strict=True):
            with self.subTest(group=new["group"], case=new["name"]):
                self.assertEqual((old["group"], old["name"]), (new["group"], new["name"]))
                self.assertTrue(new["passed"])

    def test_all_restored_settings_are_caught(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(self.recheck.run(), 24)
