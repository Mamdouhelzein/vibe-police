"""Create or validate a private review worksheet. Only reads the catalog and worksheet."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

CATALOG = Path(__file__).resolve().parents[1] / "references" / "controls.md"
STATES = ("supported", "gap", "unknown", "na")


def catalog():
    ids = []
    for line in CATALOG.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or line.startswith(("| ID |", "| ---")):
            continue
        fields = [s.strip() for s in line.strip("|").split("|")]
        if len(fields) != 3 or not all(fields) or not re.fullmatch("[A-Z]+[0-9]{2}", fields[0]):
            raise ValueError("malformed control row")
        ids.append(fields[0])
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("empty catalog or duplicate control ID")
    return ids


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def present(value):
    return isinstance(value, str) and bool(value.strip())


def validate(data, ids):
    if not isinstance(data, dict) or set(data) != {"scope", "controls"} or not present(data["scope"]):
        raise ValueError("provide a scope and controls")
    rows = data["controls"]
    if not isinstance(rows, dict) or set(rows) != set(ids):
        raise ValueError("control IDs do not match catalog")
    counts = Counter()
    issues = []
    for key in ids:
        row = rows[key]
        if (not isinstance(row, dict) or set(row) != {"status", "note"}
                or row["status"] not in STATES or not present(row["note"])):
            issues.append(key)
        else:
            counts[row["status"]] += 1
    if issues:
        raise ValueError("invalid status or missing note for " + ", ".join(issues))
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("init", help="emit a blank full-review worksheet to stdout")
    check = commands.add_parser("check", help="check coverage, never print notes")
    check.add_argument("worksheet", type=Path)
    args = parser.parse_args()
    try:
        ids = catalog()
        if args.action == "init":
            blank = {key: {"status": "", "note": ""} for key in ids}
            print(json.dumps({"scope": "", "controls": blank}, indent=2))
            return 0
        data = json.loads(args.worksheet.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        counts = validate(data, ids)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError):
        print("Cannot read catalog or worksheet as valid UTF-8 and JSON.", file=sys.stderr)
        return 2
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    print("All IDs accounted for. This does not verify security or evidence.")
    print("  ".join(f"{state}={counts[state]}" for state in STATES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
