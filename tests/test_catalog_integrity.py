"""Ensure Markdown edits cannot silently reduce full-review coverage."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class CatalogIntegrity(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        skill = Path(folder.name) / "vibe-police"
        shutil.copytree(Path(__file__).resolve().parents[1] / "skills" / "vibe-police", skill)
        self.cli = [sys.executable, str(skill / "scripts" / "coverage.py")]
        self.catalog = skill / "references" / "controls.md"
        self.source = self.catalog.read_text(encoding="utf-8")
        self.worksheet = skill / "synthetic.json"

    def test_indented_row_preserved(self):
        self.catalog.write_text(self.source.replace("| AB01 |", "  | AB01 |"), encoding="utf-8")
        rows = json.loads(subprocess.check_output(self.cli + ["init"]))["controls"]
        self.assertIn("AB01", rows)
        self.assertEqual(len(rows), 80)

    def test_omitted_row_rejected(self):
        modified = "\n".join(line for line in self.source.splitlines() if not line.startswith("| AB01 |"))
        self.check_damaged(modified)

    def test_unknown_replacement_rejected(self):
        self.check_damaged(self.source.replace("| AB01 |", "| AB11 |"))

    def check_damaged(self, modified):
        sheet = json.loads(subprocess.check_output(self.cli + ["init"]))
        sheet["scope"] = "Simulated"
        row = sheet["controls"].pop("AB01")
        if "| AB11 |" in modified:
            sheet["controls"]["AB11"] = row
        for item in sheet["controls"].values():
            item.update(status="unknown", note="Awaiting project evidence")
        self.worksheet.write_text(json.dumps(sheet), encoding="utf-8")
        self.catalog.write_text(modified, encoding="utf-8")
        for args in [["init"], ["check", str(self.worksheet)]]:
            with self.subTest(action=args[0]):
                result = subprocess.run(self.cli + args, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
