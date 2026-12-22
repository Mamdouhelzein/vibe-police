"""Check deployment evidence metadata or summarize a supplied npm audit v2 report."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys

GROUPS = ("ID", "AB", "IN", "WEB", "DATA", "INT", "OPS", "SAFE")
IDS = {f"{g}{n:02d}" for g in GROUPS for n in range(1, 11)}
AREAS = ("access", "limits", "transport", "headers-cache", "secrets",
         "storage", "dependencies", "release", "alerts", "restore")


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def load(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError
    with path.open("rb") as source:
        data = source.read(4 * 1024 * 1024 + 1)
    if len(data) > 4 * 1024 * 1024:
        raise ValueError
    return json.loads(data.decode("utf8"), object_pairs_hook=unique)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 200


def template():
    return {"environment": "", "revision": "", "areas": {
        area: {"status": "unknown", "owner": "", "reference": "", "observed": ""}
        for area in AREAS}}


def deployment(data, env, revision, days, now):
    if (not isinstance(data, dict) or set(data) != set(template()) or not text(env)
            or not text(revision) or data["environment"] != env or data["revision"] != revision
            or not isinstance(data["areas"], dict) or set(data["areas"]) != set(AREAS)
            or days < 1 or days > 365):
        raise ValueError
    missing = []
    for area, row in data["areas"].items():
        if not isinstance(row, dict) or set(row) != set(template()["areas"][area]):
            raise ValueError
        if row["status"] not in ("supported", "na", "unknown", "gap"):
            raise ValueError
        valid = (row["status"] in ("supported", "na") and text(row["owner"])
                 and text(row["reference"]) and text(row["observed"]))
        if valid:
            try:
                when = datetime.fromisoformat(row["observed"].replace("Z", "+00:00"))
                valid = when.tzinfo is not None and timedelta(0) <= now - when <= timedelta(days=days)
            except (ValueError, OverflowError):
                valid = False
        if not valid:
            missing.append(area)
    return missing


def npm(report):
    levels = ("info", "low", "moderate", "high", "critical")
    if (not isinstance(report, dict) or "error" in report or report.get("auditReportVersion") != 2
            or not isinstance(report.get("vulnerabilities"), dict)
            or not isinstance(report.get("metadata"), dict)):
        raise ValueError
    summary = report["metadata"].get("vulnerabilities")
    if not isinstance(summary, dict) or set(summary) != set(levels) | {"total"}:
        raise ValueError
    counts = dict.fromkeys(levels, 0)
    for entry in report["vulnerabilities"].values():
        if not isinstance(entry, dict) or entry.get("severity") not in levels:
            raise ValueError
        counts[entry["severity"]] += 1
    if (any(type(v) is not int or v < 0 for v in summary.values()) or
            summary != dict(counts, total=sum(counts.values()))):
        raise ValueError
    return counts


def reconcile(first, second):
    # The two passes must cover the same scope and reach their own conclusions.
    for sheet in (first, second):
        if (not isinstance(sheet, dict) or set(sheet) != {"scope", "controls"}
                or not isinstance(sheet["scope"], str) or not sheet["scope"].strip()
                or not isinstance(sheet["controls"], dict) or set(sheet["controls"]) != IDS):
            raise ValueError
        for row in sheet["controls"].values():
            if (not isinstance(row, dict) or set(row) != {"status", "note"}
                    or not isinstance(row["note"], str) or not row["note"].strip()
                    or row["status"] not in ("supported", "na", "unknown", "gap")):
                raise ValueError
    if first["scope"] != second["scope"] or first == second:
        raise ValueError
    return sorted(key for key in IDS
                  if first["controls"][key]["status"] != second["controls"][key]["status"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("init")
    dep = commands.add_parser("deployment")
    dep.add_argument("file", type=Path)
    dep.add_argument("--environment", required=True)
    dep.add_argument("--revision", required=True)
    dep.add_argument("--max-days", type=int, required=True)
    commands.add_parser("npm").add_argument("file", type=Path)
    compare = commands.add_parser("compare")
    compare.add_argument("file", type=Path)
    compare.add_argument("other", type=Path)
    a = p.parse_args()
    if a.action == "init":
        print(json.dumps(template(), indent=2))
        return 0
    try:
        data = load(a.file)
        if a.action == "npm":
            counts = npm(data)
            print("Report counts only.", " ".join(f"{k}={v}" for k, v in counts.items()))
            return int(any(counts.values()))
        if a.action == "compare":
            flags = reconcile(data, load(a.other))
            print("Differences require review." if flags else "Statuses agree. Check the evidence.",
                  *flags)
        else:
            flags = deployment(data, a.environment, a.revision, a.max_days, datetime.now(timezone.utc))
            print("Open evidence areas." if flags else "Metadata complete. Verify the actual records.",
                  *flags)
        return int(bool(flags))
    except (ValueError, OSError, RecursionError, OverflowError):
        print("Evidence invalid, duplicated or mismatched. Review remains open.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
