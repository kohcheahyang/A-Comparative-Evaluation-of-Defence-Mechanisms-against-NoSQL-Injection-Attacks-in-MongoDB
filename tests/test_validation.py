import pytest
from app.validation import (validate_login, validate_search,
                            validate_order_owner, ValidationError)


@pytest.mark.parametrize("bad", [
    {"$ne": None}, {"$gt": ""}, {"$regex": ".*"}, ["a"], None,
])
def test_rejects_structured_or_null(bad):
    with pytest.raises(ValidationError):
        validate_login("user1", bad)
    with pytest.raises(ValidationError):
        validate_order_owner(bad)
    with pytest.raises(ValidationError):
        validate_search(bad)


def test_rejects_js_injection_string():
    with pytest.raises(ValidationError):
        validate_search("' || '1'=='1")


def test_accepts_normal_input():
    assert validate_login("user1", "pw_user1") == ("user1", "pw_user1")
    assert validate_search("product_10") == "product_10"
    assert validate_order_owner("user5") == "user5"


def test_known_limitation_apostrophe_is_rejected():
    # Documented trade-off: strict allow-list over-blocks legitimate input.
    with pytest.raises(ValidationError):
        validate_search("Men's Shirt")
