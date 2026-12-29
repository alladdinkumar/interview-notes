"""Run: python test_orders.py   or: pytest -q"""
import re
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest

from client import ShopClient


# @@ tests
def test_order_is_created_and_can_be_read(shop):
    created = shop.create_order(sku="BOOK-2", quantity=3)
    assert created.status_code == 201, created.text
    order = created.json()
    assert (order["total"], order["status"]) == (750, "open")
    assert shop.get_order(order["id"]).json() == order          # it was really stored


@pytest.mark.parametrize("change, code, field", [
    ({"quantity": 0}, "QUANTITY_1_TO_10", "quantity"),
    ({"quantity": 11}, "QUANTITY_1_TO_10", "quantity"),
    ({"quantity": "2"}, "QUANTITY_1_TO_10", "quantity"),
    ({"quantity": True}, "QUANTITY_1_TO_10", "quantity"),
    ({"sku": "NOPE"}, "UNKNOWN_SKU", "sku"),
    ({"sku": None}, "UNKNOWN_SKU", "sku"),
], ids=lambda value: str(value))
def test_wrong_input_is_named(shop, change, code, field):
    r = shop.create_order(**change)
    assert (r.status_code, r.json()) == (422, {"code": code, "field": field})


def test_not_signed_in(base_url):
    assert ShopClient(base_url).create_order().status_code == 401


def test_other_users_order_looks_like_no_order(shop, new_client):
    order = shop.create_order().json()
    stranger = new_client().get_order(order["id"])
    missing = shop.get_order("does-not-exist")
    assert (stranger.status_code, stranger.json()) == (missing.status_code, missing.json())


def test_price_sent_by_client_is_ignored(shop):
    order = shop.create_order(total=1, owner="admin").json()
    assert order["total"] == 100 and order["owner"] != "admin"


def test_ten_equal_requests_at_once_make_one_order(shop):
    key = uuid.uuid4().hex
    with ThreadPoolExecutor(10) as pool:
        ids = {r.json()["id"] for r in pool.map(lambda _: shop.create_order(key=key), range(10))}
    assert len(ids) == 1


def test_errors_do_not_reveal_internals(shop):
    r = shop.call("POST", "/orders", data="{broken")
    assert r.status_code == 400 and not re.search("Traceback|File|Error", r.text)
# @@ end


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
