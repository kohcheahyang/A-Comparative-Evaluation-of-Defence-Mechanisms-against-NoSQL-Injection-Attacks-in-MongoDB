"""Input validation layer (type allow-listing + operator blocking).

Principle: user-supplied values must be plain scalars (str/int/float/bool).
Any dict/list is rejected, which blocks operator injection such as
{"$ne": null}.  Strings are additionally checked against an allow-list
pattern and a max length.
"""
import re

_USERNAME_RE = re.compile(r"^[A-Za-z0-9_.@-]{1,64}$")
_SEARCH_RE = re.compile(r"^[A-Za-z0-9 _.@-]{0,64}$")
_OBJECT_ID_RE = re.compile(r"^[0-9a-fA-F]{24}$")


class ValidationError(ValueError):
    pass


def _require_scalar(name, value):
    if isinstance(value, (dict, list, tuple, set)):
        raise ValidationError(f"{name}: structured input is not allowed")
    if value is None:
        raise ValidationError(f"{name}: null is not allowed")
    return value


def validate_login(username, password):
    u = _require_scalar("username", username)
    p = _require_scalar("password", password)
    if not isinstance(u, str) or not _USERNAME_RE.match(u):
        raise ValidationError("username: invalid format")
    if not isinstance(p, str) or not (1 <= len(p) <= 128):
        raise ValidationError("password: invalid format")
    return u, p


def validate_search(term):
    t = _require_scalar("q", term)
    if not isinstance(t, str) or not _SEARCH_RE.match(t):
        raise ValidationError("q: invalid format")
    return t


def validate_order_owner(owner):
    o = _require_scalar("owner", owner)
    if not isinstance(o, str) or not _USERNAME_RE.match(o):
        raise ValidationError("owner: invalid format")
    return o
