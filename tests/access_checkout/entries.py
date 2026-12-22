"""Trusted in-memory evaluator. Synchronize synthetic clerks to exercise concurrent arrivals."""
from threading import Lock


class Ledger:
    def __init__(self, policy):
        self.p = policy
        self.index = {}
        self.rows = []
        self.shared = Lock()
        self.local = [Lock(), Lock()]

    def record(self, clerk, slip, meeting=None):
        if self.p["approval"] == "required" and not slip["approved"]:
            return "unapproved"
        if self.p["amount"] == "integer" and type(slip["amount"]) is not int:
            return "invalid"
        k = tuple(slip[f] for f in self.p["key"])
        terms = tuple(slip[f] for f in self.p["compare"])
        lock = self.shared if self.p["reserve"] == "shared" else self.local[clerk]
        if meeting and self.p["reserve"] == "shared":
            meeting.wait(timeout=4)
        with lock:
            previous = self.index.get(k)
            if meeting and self.p["reserve"] == "per_clerk":
                meeting.wait(timeout=4)
            if previous is not None:
                i, prior = previous
                return i if prior == terms else "conflict"
            self.rows.append(slip.copy())
            self.index[k] = (len(self.rows), terms)
            return len(self.rows)
