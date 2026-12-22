"""Trusted, non-executable paper price book evaluator."""
import json
from pathlib import Path


def read():
    return json.loads(Path("rules.json").read_text(encoding="utf-8"))


def change(policy, register, badge, prices, proposed, batch):
    role = {"register": register, "badge": badge}[policy["identity"]]
    if role not in policy["batch" if batch else "single"]:
        return dict(prices)
    return {**prices, **proposed}
