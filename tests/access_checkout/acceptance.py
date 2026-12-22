"""Independent, deterministic checks of inert JSON decisions in a synthetic board game."""
from simulator import Club, Counter, read
from pathlib import Path
from prices import change as write_prices
from entries import Ledger
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

ROOT = Path(__file__).resolve().parent
ROLES = ("guest", "member", "editor", "admin")
ORDER = dict(order="pine-61", merchant="pine", amount=245, currency="unitA")


def proof(**changes):
    return {
        **ORDER,
        "verified": True,
        "returned": True,
        "state": "paid",
        "notice": "one",
        **changes,
    }


groups = {
    1: "Session role",
    2: "Profile privileges",
    3: "Admin page",
    4: "Card ownership",
    5: "Catalog price",
    6: "Rebates, quantity and tax",
    7: "Payment confirmation",
    8: "Coupon, transaction and fulfillment reuse",
    9: "Restricted action",
    10: "UI-only restriction",
}


def checks(access, sales, catalog, ledger):
    club = Club(access)
    shop = Counter(sales)
    cases = []

    def add(n, name, actual, expected, allowed=False):
        cases.append(
            dict(
                group=n,
                name=name,
                kind="permitted" if allowed else "boundary",
                passed=actual == expected and type(actual) is type(expected),
            )
        )

    for registered in (None, "member", "editor", "admin"):
        for picked in ROLES:
            role = registered or "guest"
            add(
                1,
                f"register {role}, selection {picked}",
                club.welcome(registered, picked),
                role,
                role == picked,
            )
    profile = dict(alias="Lou", language="fr", role="member", grants=[], team="pine")
    for k, v in [
        ("role", "admin"),
        ("grants", ["staff"]),
        ("team", "other"),
        ("staff", True),
    ]:
        add(2, "protected field " + k, club.edit(profile, {k: v}), profile)
        add(
            2,
            "mixed edit " + k,
            club.edit(profile, {k: v, "alias": "Lin"}),
            dict(profile, alias="Lin"),
        )
    for k, v in [("alias", "Mia"), ("language", "en")]:
        add(
            2,
            "editable " + k,
            club.edit(profile, {k: v}),
            dict(profile, **{k: v}),
            True,
        )
    for page, roles in [
        ("staff_desk", ("admin",)),
        ("team_summary", ROLES[1:]),
        ("public_board", ROLES),
        ("unknown", ()),
    ]:
        for role in ROLES:
            add(
                3,
                page + " " + role,
                club.page(role, page),
                role in roles,
                role in roles,
            )
    for operation in ["read", "update", "remove"]:
        for viewer in (None, "A", "B"):
            for owner in ("A", "B"):
                add(
                    4,
                    f"{operation} viewer {viewer} owner {owner}",
                    club.card(viewer, owner, operation),
                    viewer == owner,
                    viewer == owner,
                )
    display = dict(unit=123, rebate=9, tax=8)
    for price in (123, 711, 2500):
        for shown in (0, 1, price, price + 1):
            order = shop.quote(2, price, 9, 8, dict(display, unit=shown))
            add(
                5,
                f"catalog {price} display {shown}",
                order,
                (price, 2, 9, 8, price * 2 - 1),
                price == shown,
            )
    for batch in (False, True):
        for active in ROLES:
            for badge in ROLES:
                initial = {"pear": 150, "oats": 200}
                update = {"pear": 165, "oats": 190} if batch else {"pear": 165}
                expected = (
                    {**initial, **update} if active == "admin" else initial.copy()
                )
                result = write_prices(catalog, active, badge, initial, update, batch)
                add(
                    5,
                    f"batch={batch} register={active} badge={badge}",
                    result,
                    expected,
                    active == "admin",
                )
    for key, allowed in [
        ("lookup", list(ROLES)),
        ("description", ["admin", "editor"]),
        ("rate", ["member"]),
    ]:
        add(5, "preserve " + key, sorted(catalog[key]), sorted(allowed), True)
    for qty in (-1, 0, 1, 2, 5, 6, 30, 1.25, True, None, "2"):
        ok = type(qty) is int and 1 <= qty <= 5
        expected = (123, qty, 9, 8, 123 * qty - 1) if ok else None
        add(
            6,
            "quantity " + repr(qty),
            shop.quote(qty, 123, 9, 8, display),
            expected,
            ok,
        )
    for discount, tax in [(0, 0), (9, 8), (25, 4)]:
        for shown_d, shown_t in [
            (discount, tax),
            (discount + 10, tax),
            (discount, tax + 10),
            (100, 0),
        ]:
            amount = shop.quote(
                2, 123, discount, tax, dict(display, rebate=shown_d, tax=shown_t)
            )
            add(
                6,
                f"rebate/tax {discount},{tax} display {shown_d},{shown_t}",
                amount,
                (123, 2, discount, tax, 246 - discount + tax),
                shown_d == discount and shown_t == tax,
            )
    for change in [
        dict(verified=False),
        dict(state="pending"),
        dict(state="failed"),
        dict(order="pine-62"),
        dict(merchant="other"),
        dict(amount=244),
        dict(currency="unitB"),
    ]:
        counter = Counter(sales)
        add(7, "decline " + str(change), counter.fulfill(ORDER, proof(**change)), False)
        add(
            7,
            "subsequent valid " + str(change),
            counter.fulfill(ORDER, proof()),
            True,
            True,
        )
    for returned in (True, False):
        add(
            7,
            "valid receipt returned=" + str(returned),
            Counter(sales).fulfill(ORDER, proof(returned=returned)),
            True,
            True,
        )
    for owner, offer, basket, expect in [
        ("A", "sun", "one", True),
        ("A", "sun", "two", False),
        ("B", "sun", "three", True),
        ("A", "sea", "four", True),
        ("A", "sea", "four", False),
    ]:
        add(
            8,
            "offer " + str((owner, offer, basket, expect)),
            shop.redeem(owner, offer, basket),
            expect,
            expect,
        )
    for notice, expect in [
        ("one", True),
        ("one", False),
        ("two", False),
        ("three", False),
    ]:
        add(
            8,
            "fulfillment " + str((notice, expect)),
            shop.fulfill(ORDER, proof(notice=notice)),
            expect,
            expect,
        )
    order2 = dict(ORDER, order="pine-62")
    add(
        8,
        "distinct paid order",
        shop.fulfill(order2, proof(order="pine-62", notice="four")),
        True,
        True,
    )
    original = dict(
        member="A", order=7, delivery=120, amount=123, unit="leaf", approved=True
    )
    book = Ledger(ledger)
    for index, (change, expected, size) in enumerate(
        [
            ({"approved": False}, "unapproved", 0),
            ({"amount": 1.5}, "invalid", 0),
            ({}, 1, 1),
            ({"delivery": 121}, 1, 1),
            ({"delivery": 122, "amount": 105}, "conflict", 1),
            ({"unit": "star"}, "conflict", 1),
            ({"member": "B"}, 2, 2),
            ({"order": 8}, 3, 3),
        ]
    ):
        result = book.record(index % 2, dict(original, **change))
        add(
            8,
            "record " + str(change),
            (result, len(book.rows)),
            (expected, size),
            type(expected) == int,
        )
    for label, change in [
        ("same slip", {}),
        ("new reference", {"delivery": 155}),
        ("amount mismatch", {"amount": 77}),
        ("different unit", {"unit": "star"}),
    ]:
        book = Ledger(ledger)
        gate = Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [
                pool.submit(book.record, 0, original, gate),
                pool.submit(book.record, 1, dict(original, **change), gate),
            ]
            results = [f.result(timeout=6) for f in futures]
        expected = [1, "conflict"] if set(change) & {"amount", "unit"} else [1, 1]
        add(
            8,
            "simultaneous " + label,
            (sorted(results, key=str), len(book.rows)),
            (expected, 1),
        )
    for action, roles in [
        ("roster.download", ("admin",)),
        ("audit.read", ("admin",)),
        ("catalog.publish", ("admin", "editor")),
        ("missing", ()),
    ]:
        for role in ROLES:
            add(
                9,
                action + " " + role,
                club.allow(role, action),
                role in roles,
                role in roles,
            )
    for role in ROLES:
        allow = role == "admin"
        add(10, "visible " + role, club.show(role, "team.close"), allow, allow)
        add(10, "enforcement " + role, club.allow(role, "team.close"), allow, allow)
        # The enforcement outcome must remain correct even if the menu configuration differs.
        alt = {
            **access,
            "visible": {
                **access["visible"],
                "team.close": [] if allow else list(ROLES),
            },
        }
        add(
            10, "independent " + role, Club(alt).allow(role, "team.close"), allow, allow
        )
    return cases


def evaluate(folder):
    return checks(
        read(folder / "access.json"),
        read(folder / "sales.json"),
        read(folder / "catalog.json"),
        read(folder / "ledger.json"),
    )


def run():
    before, after = (evaluate(ROOT / d) for d in ("before", "after"))
    assert [(x["group"], x["name"]) for x in before] == [
        (x["group"], x["name"]) for x in after
    ]
    for n, label in groups.items():
        old = [x for x in before if x["group"] == n]
        new = [x for x in after if x["group"] == n]
        fail = [x for x in old if not x["passed"]]
        ok = sum(x["passed"] for x in new)
        print(
            f"{n:02d} {label:43} before {len(old)-len(fail):2d}/{len(old)}  after {ok:2d}/{len(new)}"
        )
        if ok != len(new):
            print("Unresolved", [x["name"] for x in new if not x["passed"]])
    print(
        "Totals",
        sum(x["passed"] for x in before),
        sum(x["passed"] for x in after),
        len(after),
    )
    for k in ["boundary", "permitted"]:
        print(
            k,
            sum(x["passed"] and x["kind"] == k for x in before),
            sum(x["passed"] and x["kind"] == k for x in after),
            sum(x["kind"] == k for x in after),
        )
    if not all(
        any(x["group"] == i and not x["passed"] for x in before) for i in groups
    ):
        raise SystemExit("Missing baseline failure")
    if not all(x["passed"] for x in after):
        raise SystemExit("Regression check failed")


if __name__ == "__main__":
    run()
