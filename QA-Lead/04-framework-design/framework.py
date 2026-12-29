"""A small but complete slice of a layered framework. Runs on its own: the service is faked."""
import os
import time
import uuid
from dataclasses import dataclass, field, replace
from functools import wraps


@dataclass(frozen=True)
class Config:                                     # core: read once, from the environment
    base_url: str
    timeout_s: float

    @classmethod
    def load(cls):
        env = os.environ.get("TEST_ENV", "qa")
        return cls(base_url=f"https://{env}.example.test", timeout_s=float(os.environ.get("TIMEOUT", "5")))


def retry(times=3, delay=0.01, on=(ConnectionError,)):
    """For the network only. Never wrap an assertion in a retry."""
    def wrap(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except on:
                    if attempt == times:
                        raise
                    time.sleep(delay * 2 ** (attempt - 1))
        return inner
    return wrap


@dataclass(frozen=True)
class Order:                                      # data: a builder with safe defaults
    sku: str = "BOOK-1"
    quantity: int = 1
    user: str = field(default_factory=lambda: f"user-{uuid.uuid4().hex[:8]}")   # unique, so parallel-safe

    def with_quantity(self, n):
        return replace(self, quantity=n)


class OrderClient:                                # domain: the only place that knows the API
    def __init__(self, transport, config):
        self.transport, self.config = transport, config

    @retry()
    def place(self, order):
        return self.transport("POST", f"{self.config.base_url}/orders", vars(order), self.config.timeout_s)


class FakeService:                                # stands in for the real system in this example
    def __init__(self, failures=0):
        self.failures, self.calls = failures, 0

    def __call__(self, method, url, body, timeout):
        self.calls += 1
        if self.calls <= self.failures:
            raise ConnectionError("reset")
        return (201, {"id": "o-1", **body}) if body["quantity"] > 0 else (422, {"error": "quantity must be positive"})


# tests: behaviour only
def test_order_is_created():
    status, body = OrderClient(FakeService(), Config.load()).place(Order().with_quantity(2))
    assert (status, body["quantity"]) == (201, 2)


def test_zero_quantity_is_rejected():
    status, body = OrderClient(FakeService(), Config.load()).place(Order().with_quantity(0))
    assert status == 422 and "positive" in body["error"]


def test_client_survives_a_network_blip():
    service = FakeService(failures=2)
    assert OrderClient(service, Config.load()).place(Order())[0] == 201
    assert service.calls == 3


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
