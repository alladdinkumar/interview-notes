"""The client layer: the only place that knows addresses, sign-in, timeouts and logging."""
import logging

import requests

log = logging.getLogger("api")


# @@ client
class ShopClient:
    def __init__(self, base, timeout=(3, 10)):          # seconds to connect, seconds to answer
        self.base, self.timeout, self.http = base, timeout, requests.Session()

    def call(self, method, path, **options):
        r = self.http.request(method, self.base + path, timeout=self.timeout, **options)
        log.info("%s %s -> %s in %.0f ms, request id %s", method, path, r.status_code,
                 r.elapsed.total_seconds() * 1000, r.headers.get("X-Request-Id"))
        return r                                         # no raise: negative tests need the answer

    def login(self, user):
        token = self.call("POST", "/login", json={"user": user}).json()["token"]
        self.http.headers["Authorization"] = f"Bearer {token}"
        return self

    def create_order(self, key=None, **fields):
        body = {"sku": "BOOK-1", "quantity": 1} | fields  # a valid order, and the test changes one thing
        return self.call("POST", "/orders", json=body, headers={"Idempotency-Key": key} if key else {})

    def get_order(self, order_id):
        return self.call("GET", f"/orders/{order_id}")
# @@ end
