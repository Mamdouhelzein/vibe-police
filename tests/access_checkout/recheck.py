"""Reintroduce one prior value at a time in memory, never in the files."""
from acceptance import checks, ROOT, read
from copy import deepcopy


def leaves(before, after, path=()):
    if isinstance(before, dict) and isinstance(after, dict):
        if set(before) != set(after):
            raise ValueError("Unexpected fields")
        for key in before:
            yield from leaves(before[key], after[key], path + (key,))
    elif before != after:
        yield path, before


def run():
    snapshots = [
        {
            name: read(ROOT / folder / (name + ".json"))
            for name in ["access", "sales", "catalog", "ledger"]
        }
        for folder in ["before", "after"]
    ]
    old, new = snapshots
    if not all(x["passed"] for x in checks(**new)):
        raise SystemExit("Corrected sample has failures.")
    total = 0
    for path, original in leaves(old, new):
        trial = deepcopy(new)
        node = trial
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = original
        missed = [x for x in checks(**trial) if not x["passed"]]
        print("/".join(path), len(missed), "failed expectations with the prior setting")
        if not missed:
            raise SystemExit("Undetected prior setting")
        total += 1
    print(total, "of", total, "individual changes detected by the acceptance suite")
    return total


if __name__ == "__main__":
    run()
