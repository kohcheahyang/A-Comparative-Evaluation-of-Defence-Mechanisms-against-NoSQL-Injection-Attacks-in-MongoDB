"""Legitimate requests used to measure the FALSE-POSITIVE (over-blocking) rate.
Every request here is a normal user action and SHOULD succeed (HTTP 200).
Some are deliberately 'awkward but legitimate' (apostrophes, accents) because
a strict allow-list validator may wrongly reject them.
"""
from .client import Client

# (id, kind, payload)
BENIGN = (
    [(f"L{i}", "login", {"username": f"user{i}", "password": f"pw_user{i}"}) for i in range(1, 9)]
    + [(f"O{i}", "orders", {"owner": f"user{i}"}) for i in range(1, 9)]
    + [(f"P{i}", "products", {"name": f"product_{i}"}) for i in range(1, 9)]
    + [
        ("P_apos", "products", {"name": "Men's Shirt"}),
        ("P_accent", "products", {"name": "Café Latte"}),
        ("P_amp", "products", {"name": "Salt & Pepper"}),
        ("P_long", "products", {"name": "a" * 80}),
    ]
)


def run_one(cfg, item):
    _id, kind, body = item
    c = Client(cfg)
    if kind == "login":
        r, ms = c.login(body["username"], body["password"])
    else:
        c.login("user1", "pw_user1")
        path = "/orders/search" if kind == "orders" else "/products/search"
        r, ms = c.post(path, body)
    rejected = r.status_code != 200
    try:
        by = r.json().get("blocked_by")
    except Exception:
        by = None
    return rejected, by, r.status_code, ms
