"""Offline packaging, coverage and example checks. Run from the repository root."""
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "website-security-review"
CLI = [sys.executable, str(SKILL / "scripts" / "coverage.py")]


class WorksheetTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(subprocess.check_output(CLI + ["init"]))
        self.data["scope"] = "Private synthetic review"
        self.rows = self.data["controls"]
        self.assertEqual(len(self.rows), 80)
        for row in self.rows.values():
            row.update(status="unknown", note="PRIVATE_MARKER missing owner evidence")

    def check(self, valid=False, raw=None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "private.json"
            path.write_text(json.dumps(self.data) if raw is None else raw, encoding="utf-8")
            run = subprocess.run(CLI + ["check", str(path)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0 if valid else 2, run.stderr)
        self.assertNotIn("PRIVATE_MARKER", run.stdout + run.stderr)
        return run.stdout

    def test_counts(self):
        for key, state in zip(["IN02", "AB01", "INT09"], ["supported", "gap", "na"]):
            self.rows[key]["status"] = state
        output = self.check(True)
        for total in ("supported=1", "gap=1", "unknown=77", "na=1"):
            self.assertIn(total, output)

    def test_missing_and_unrecognized_ids(self):
        self.rows.pop("AB01")
        self.check()
        self.rows["PRIVATE_MARKER"] = {}
        self.check()

    def test_reject_empty_notes_and_invalid_status(self):
        self.rows["IN02"]["note"] = " "
        self.check()
        self.rows["IN02"] = {"status": "done", "note": "PRIVATE_MARKER"}
        self.check()

    def test_invalid_document(self):
        self.check(raw='{"scope":"PRIVATE_MARKER","scope":"x","controls":{}}')
        self.check(raw="PRIVATE_MARKER")
        self.data["scope"] = ""
        self.check()

    def test_duplicate_even_when_otherwise_complete(self):
        self.check(raw='{"scope":"PRIVATE_MARKER",' + json.dumps(self.data)[1:])


class PackageTests(unittest.TestCase):
    def test_local_links(self):
        for file in ROOT.rglob("*.md"):
            for path in re.findall(r'\]\(([^)#]+)', file.read_text(encoding="utf-8")):
                if not path.startswith("https://"):
                    self.assertTrue((file.parent / path).is_file(), (file, path))

    def test_sql_example(self):
        # Exercise the documented pattern independently without evaluating Markdown.
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE notes (title TEXT, tenant_id INTEGER, author TEXT, created_at INTEGER)")
        db.executemany("INSERT INTO notes VALUES (?,?,?,?)",
                       [("A", 1, "O'Neil", 1), ("B", 2, "O'Neil", 2)])
        def select(sort):
            columns = {"recent": "created_at", "title": "title"}
            if sort not in columns:
                raise ValueError("Unknown sort option")
            sql = "SELECT title FROM notes WHERE tenant_id = ? AND author = ? ORDER BY " + columns[sort]
            return db.execute(sql, (1, "O'Neil")).fetchall()
        self.assertEqual(select("recent"), [("A",)])
        with self.assertRaises(ValueError):
            select("unsupported")


if __name__ == "__main__":
    unittest.main()
