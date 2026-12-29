"""A small shop API to test against. Only the standard library, data in memory."""
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PRICES = {"BOOK-1": 100, "BOOK-2": 250}


class Shop(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    tokens, orders, keys, lock = {}, {}, {}, threading.Lock()

    def log_message(self, *args):
        pass

    def answer(self, status, body=None):
        data = b"" if body is None else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("X-Request-Id", uuid.uuid4().hex[:8])
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def problem(self, status, code, field=None):
        self.answer(status, {"code": code, "field": field})

    def user(self):
        return self.tokens.get(self.headers.get("Authorization", "").removeprefix("Bearer "))

    def do_GET(self):
        if not self.user():
            return self.problem(401, "NOT_SIGNED_IN")
        order = self.orders.get(self.path.removeprefix("/orders/"))
        if not order or order["owner"] != self.user():      # do not reveal that it exists
            return self.problem(404, "NO_SUCH_ORDER")
        self.answer(200, order)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            body = json.loads(raw)
        except ValueError:
            return self.problem(400, "NOT_JSON")
        if self.path == "/login":
            token = uuid.uuid4().hex
            self.tokens[token] = body["user"]
            return self.answer(200, {"token": token})
        if not self.user():
            return self.problem(401, "NOT_SIGNED_IN")
        sku, quantity = body.get("sku"), body.get("quantity")
        if sku not in PRICES:
            return self.problem(422, "UNKNOWN_SKU", "sku")
        if type(quantity) is not int or not 1 <= quantity <= 10:
            return self.problem(422, "QUANTITY_1_TO_10", "quantity")
        with self.lock:                                      # the key belongs to one user
            key = (self.user(), self.headers.get("Idempotency-Key"))
            if key[1] and key in self.keys:
                return self.answer(201, self.orders[self.keys[key]])
            order = {"id": uuid.uuid4().hex[:8], "owner": self.user(), "sku": sku, "quantity": quantity,
                     "total": PRICES[sku] * quantity, "status": "open"}
            self.orders[order["id"]] = order
            if key[1]:
                self.keys[key] = order["id"]
        self.answer(201, order)


def start():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Shop)     # port 0: any free port, so runs never collide
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


if __name__ == "__main__":
    server, address = start()
    server.shutdown()
    assert address.startswith("http://127.0.0.1:")
