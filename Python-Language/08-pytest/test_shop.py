import os
import sys

import pytest


class Shop:
    def __init__(self, path):
        self.path, self.orders = path, []

    def order(self, item, quantity):
        if not 1 <= quantity <= 10:
            raise ValueError(f"quantity must be 1 to 10, got {quantity}")
        self.orders.append((item, quantity))
        self.path.write_text(str(self.orders), encoding="utf-8")
        return len(self.orders)

    def close(self):
        self.path = None


def shop_url():
    return os.environ.get("SHOP_URL", "http://localhost")


# @@ fixtures
@pytest.fixture(scope="session")
def token():                                    # expensive and read only: once
    return "token-123"


@pytest.fixture
def shop(tmp_path, token):                      # fixtures can use other fixtures
    shop = Shop(tmp_path / "orders.txt")
    yield shop                                  # the test runs here
    shop.close()                                # also after a failure


@pytest.fixture
def make_order(shop):                           # a factory: the test decides how many
    def make(item="book", quantity=1):
        return shop.order(item, quantity)
    return make


def test_orders_are_numbered(make_order, shop):
    assert make_order() == 1
    assert make_order("pen", 3) == 2
    assert "pen" in shop.path.read_text(encoding="utf-8")


# @@ params
@pytest.mark.parametrize("quantity", [1, 2, 9, 10])
def test_valid_quantity(shop, quantity):
    assert shop.order("book", quantity) == 1


@pytest.mark.parametrize("quantity", [
    pytest.param(0, id="below the limit"),
    pytest.param(11, id="above the limit"),
    pytest.param(-1, id="negative"),
])
def test_invalid_quantity(shop, quantity):
    with pytest.raises(ValueError, match="1 to 10"):
        shop.order("book", quantity)
    assert shop.orders == []                    # and nothing was stored


# @@ patch
def test_url_from_environment(monkeypatch):
    monkeypatch.setenv("SHOP_URL", "https://staging.example")
    assert shop_url() == "https://staging.example"      # restored after the test


def test_default_url(monkeypatch):
    monkeypatch.delenv("SHOP_URL", raising=False)
    assert shop_url() == "http://localhost"
# @@ end


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
