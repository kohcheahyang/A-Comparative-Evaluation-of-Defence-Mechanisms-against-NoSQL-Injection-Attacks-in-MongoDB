"""Create roles/users and (re)seed the shop database.

Usage:  python -m scripts.seed --users 200 --orders 20000 --products 2000
"""
import argparse, random
from app import config as C
from app.db import root_db

STATUSES = ["pending", "shipped", "delivered", "cancelled"]


def create_roles_and_users(db):
    """Least-privilege roles used by the 'rbac' and 'combined' configurations."""
    def role(name, privileges):
        try:
            db.command("dropRole", name)
        except Exception:
            pass
        db.command("createRole", name, privileges=privileges, roles=[])

    def user(name, pwd, roles):
        try:
            db.command("dropUser", name)
        except Exception:
            pass
        db.command("createUser", name, pwd=pwd, roles=roles)

    res = lambda coll: {"db": C.DB_NAME, "collection": coll}
    # customer: read users/orders/products, write only 'orders' (no remove!)
    role("customer_role", [
        {"resource": res("users"), "actions": ["find"]},
        {"resource": res("products"), "actions": ["find"]},
        {"resource": res("orders"), "actions": ["find", "insert", "update"]},
    ])
    # admin report account: read-only on everything incl. payments
    role("admin_report_role", [
        {"resource": res(c), "actions": ["find"]}
        for c in ("users", "products", "orders", "payments")
    ])
    user("app_customer", "customer_pass_local_only", ["customer_role"])
    user("app_admin", "admin_pass_local_only", ["admin_report_role"])


def reset_data(db, n_users=200, n_orders=20000, n_products=2000, seed=42):
    rnd = random.Random(seed)
    for c in ("users", "orders", "products", "payments"):
        db[c].drop()
    users = [{"username": "admin", "password": "Adm!n_local_pw", "role": "admin"}]
    users += [{"username": f"user{i}", "password": f"pw_user{i}", "role": "customer"}
              for i in range(1, n_users)]
    db.users.insert_many(users)
    db.users.create_index("username", unique=True)
    db.orders.insert_many([
        {"owner": f"user{rnd.randint(1, n_users - 1)}",
         "status": rnd.choice(STATUSES), "amount": round(rnd.uniform(5, 500), 2)}
        for _ in range(n_orders)])
    db.orders.create_index([("owner", 1), ("status", 1)])
    db.products.insert_many([
        {"name": f"product_{i}", "price": round(rnd.uniform(1, 300), 2)}
        for i in range(n_products)])
    db.payments.insert_many([
        {"owner": f"user{i}", "card_last4": f"{rnd.randint(0, 9999):04d}"}
        for i in range(1, min(n_users, 50))])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--users", type=int, default=200)
    ap.add_argument("--orders", type=int, default=20000)
    ap.add_argument("--products", type=int, default=2000)
    a = ap.parse_args()
    db = root_db()
    create_roles_and_users(db)
    reset_data(db, a.users, a.orders, a.products)
    print("seeded:", {c: db[c].count_documents({}) for c in
                      ("users", "orders", "products", "payments")})
