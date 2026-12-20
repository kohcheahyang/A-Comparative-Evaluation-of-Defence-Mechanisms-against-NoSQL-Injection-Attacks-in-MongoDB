"""Deliberately vulnerable demo shop used ONLY for a local, controlled study
of NoSQL injection defences.  Never deploy or expose this application.

The defence configuration is chosen per request with the header
`X-Defence-Config` (none | rbac | validation | combined) so that every
configuration is exercised by the *same* code, data and server process.
"""
import secrets
from flask import Flask, request, jsonify
from pymongo.errors import OperationFailure

from . import config as C
from .db import db_for
from .validation import (ValidationError, validate_login, validate_search,
                         validate_order_owner)

app = Flask(__name__)
SESSIONS = {}  # token -> {"username":..., "role":...}


def _cfg():
    cfg = request.headers.get("X-Defence-Config", "none")
    if cfg not in C.CONFIGS:
        raise ValueError("unknown config")
    return cfg


def _uses_validation(cfg):
    return cfg in ("validation", "combined")


def _session():
    tok = request.headers.get("Authorization", "")
    return SESSIONS.get(tok)


@app.errorhandler(ValidationError)
def _bad_input(e):
    return jsonify(ok=False, blocked_by="validation", error=str(e)), 400


@app.errorhandler(OperationFailure)
def _db_error(e):
    # MongoDB error code 13 = Unauthorized (blocked by database RBAC).
    # Any other server error (e.g. a JS syntax error caused by injection)
    # is reported separately so it is NOT counted as an RBAC block.
    if e.code == 13:
        return jsonify(ok=False, blocked_by="rbac", error="database denied"), 403
    return jsonify(ok=False, blocked_by=None, error="database error",
                   code=e.code), 500


@app.get("/health")
def health():
    return jsonify(ok=True)


@app.post("/login")
def login():
    cfg = _cfg()
    body = request.get_json(force=True, silent=True) or {}
    username, password = body.get("username"), body.get("password")
    if _uses_validation(cfg):
        username, password = validate_login(username, password)
    # VULNERABLE when no validation: values go straight into the filter
    user = db_for(cfg, "customer").users.find_one(
        {"username": username, "password": password})
    if not user:
        return jsonify(ok=False, error="invalid credentials"), 401
    token = secrets.token_hex(16)
    SESSIONS[token] = {"username": user["username"], "role": user["role"]}
    return jsonify(ok=True, token=token, role=user["role"],
                   username=user["username"])


@app.post("/orders/search")
def orders_search():
    cfg = _cfg()
    s = _session()
    if not s:
        return jsonify(ok=False, error="login required"), 401
    body = request.get_json(force=True, silent=True) or {}
    owner = body.get("owner")
    if _uses_validation(cfg):
        owner = validate_order_owner(owner)
    docs = list(db_for(cfg, s["role"]).orders.find(
        {"owner": owner}, {"_id": 0}).limit(1000))
    return jsonify(ok=True, count=len(docs),
                   owners=sorted({d["owner"] for d in docs})[:50])


@app.post("/products/search")
def products_search():
    cfg = _cfg()
    s = _session()
    if not s:
        return jsonify(ok=False, error="login required"), 401
    body = request.get_json(force=True, silent=True) or {}
    name = body.get("name")
    if _uses_validation(cfg):
        name = validate_search(name)
    # VULNERABLE when no validation: string concatenation inside $where (JS)
    js = "this.name == '" + str(name) + "'"
    docs = list(db_for(cfg, s["role"]).products.find({"$where": js}, {"_id": 0})
                .limit(1000))
    return jsonify(ok=True, count=len(docs))


@app.post("/orders/delete_cancelled")
def orders_delete_cancelled():
    cfg = _cfg()
    s = _session()
    if not s:
        return jsonify(ok=False, error="login required"), 401
    body = request.get_json(force=True, silent=True) or {}
    owner = body.get("owner")
    if _uses_validation(cfg):
        owner = validate_order_owner(owner)
    res = db_for(cfg, s["role"]).orders.delete_many(
        {"owner": owner, "status": "cancelled"})
    return jsonify(ok=True, deleted=res.deleted_count)


@app.get("/admin/payments")
def admin_payments():
    cfg = _cfg()
    s = _session()
    if not s or s["role"] != "admin":
        return jsonify(ok=False, error="admin only"), 403
    docs = list(db_for(cfg, "admin").payments.find({}, {"_id": 0}).limit(5))
    return jsonify(ok=True, count=len(docs))


if __name__ == "__main__":
    # Bound to loopback on purpose.
    app.run(host="127.0.0.1", port=5000, threaded=True)
