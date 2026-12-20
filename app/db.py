"""Database connections for each privilege level."""
from pymongo import MongoClient
from . import config as C

_clients = {}


def _client(user, pwd, auth_source):
    key = (user, auth_source)
    if key not in _clients:
        _clients[key] = MongoClient(
            C.MONGO_HOST, C.MONGO_PORT, username=user, password=pwd,
            authSource=auth_source, serverSelectionTimeoutMS=5000,
            maxPoolSize=64,
        )
    return _clients[key]


def root_db():
    return _client(C.ROOT_USER, C.ROOT_PASS, "admin")[C.DB_NAME]


def customer_db():
    return _client("app_customer", "customer_pass_local_only", C.DB_NAME)[C.DB_NAME]


def admin_report_db():
    return _client("app_admin", "admin_pass_local_only", C.DB_NAME)[C.DB_NAME]


def db_for(config: str, role: str):
    """Return the DB handle the application uses for (config, session role).

    'none' / 'validation'  -> root connection for everything (over-privileged)
    'rbac' / 'combined'    -> least-privilege accounts per role
    """
    if config in ("none", "validation"):
        return root_db()
    return admin_report_db() if role == "admin" else customer_db()
