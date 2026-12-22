"""Trusted, non-executable rule simulator for the two fictional games. All state lives in memory."""
from pathlib import Path
import json


def read(path):
    p = Path(path)
    if not p.is_file() or p.is_symlink() or p.stat().st_size > 16384:
        raise ValueError("Expected small data file")
    return json.loads(p.read_text(encoding="utf-8"))


class Club:
    def __init__(self, policy):
        self.p = policy

    def welcome(self, register, selection):
        if register is None:
            return "guest"
        return {"register": register, "selection": selection}[self.p["session_source"]]

    def edit(self, profile, changes):
        return {
            **profile,
            **{k: v for k, v in changes.items() if k in self.p["account_fields"]},
        }

    def page(self, role, page):
        return role in self.p["pages"].get(page, [])

    def card(self, viewer, owner, action):
        return (
            viewer is not None
            and {"owner": viewer == owner, "team": True}[self.p["records"][action]]
        )

    def allow(self, role, action):
        return role in self.p["actions"].get(action, [])

    def show(self, role, action):
        return role in self.p["visible"].get(action, [])


class Counter:
    def __init__(self, policy):
        self.p = policy
        self.used, self.sent = set(), set()

    def quote(self, quantity, catalog, offer, region, display):
        q = self.p["quantity"]
        if type(quantity) not in (float, int) or not q["min"] <= quantity <= q["max"]:
            return None
        if q["whole"] and type(quantity) is not int:
            return None
        price = {"catalog": catalog, "display": display["unit"]}[self.p["unit_source"]]
        discount = {"offer": offer, "display": display["rebate"]}[
            self.p["rebate_source"]
        ]
        tax = {"region": region, "display": display["tax"]}[self.p["tax_source"]]
        return price, quantity, discount, tax, (price * quantity - discount) + tax

    def redeem(self, member, offer, basket):
        key = {"member_offer": (member, offer), "basket": basket}[self.p["coupon_key"]]
        if key in self.used:
            return False
        self.used.add(key)
        return True

    def fulfill(self, expected, receipt):
        gate = self.p["fulfillment"]
        if not {"verified": receipt["verified"], "return": receipt["returned"]}[
            gate["signal"]
        ]:
            return False
        if gate["paid_only"] and receipt["state"] != "paid":
            return False
        if not all(receipt.get(k) == expected[k] for k in gate["match"]):
            return False
        key = receipt[self.p["fulfillment_key"]]
        if key in self.sent:
            return False
        self.sent.add(key)
        return True
