"""A small shop to practise load testing on, with a bottleneck you can find.

    python practice_server.py 8000      serve http://localhost:8000
    python practice_server.py           quick self-test

POST /login {"user": "u1"}              -> {"token": "..."}      take the token from here (correlation)
GET  /products                          -> fast, no database
POST /orders  Authorization: Bearer ... -> slow part: 4 "database connections", 20 ms each
"""
import json
import secrets
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CONNECTIONS, QUERY_S = 4, 0.020            # so orders cannot pass 4 / 0.020 = 200 per second
pool = threading.Semaphore(CONNECTIONS)
tokens = set()


class Shop(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"          # keep connections open, as real servers do
    disable_nagle_algorithm = True         # otherwise small replies can wait about 40 ms
    timeout = 60

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/products":
            self.reply(200, [{"sku": f"BOOK-{i}", "price": 100 + i} for i in range(20)])
        else:
            self.reply(404, {"error": "not found"})

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            body = json.loads(raw or b"{}")
        except ValueError:
            return self.reply(400, {"error": "not JSON"})
        if self.path == "/login":
            token = secrets.token_hex(8)
            tokens.add(token)
            return self.reply(200, {"token": token})
        if self.path != "/orders":
            return self.reply(404, {"error": "not found"})
        if self.headers.get("Authorization", "").removeprefix("Bearer ") not in tokens:
            return self.reply(401, {"error": "log in first"})
        with pool:                          # everyone else waits here
            time.sleep(QUERY_S)
        self.reply(201, {"id": secrets.token_hex(4), "sku": body.get("sku")})

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    request_queue_size = 512               # room for many users connecting at once
    daemon_threads = True


def call(base, path, body=None, token=""):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(base + path, data, {"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(request, timeout=10) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    server = Server(("127.0.0.1", port), Shop)
    if port:
        print(f"Serving http://localhost:{port}  (Ctrl+C to stop)")
        server.serve_forever()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    assert call(base, "/orders", {"sku": "BOOK-1"})[0] == 401
    token = call(base, "/login", {"user": "u1"})[1]["token"]
    assert call(base, "/orders", {"sku": "BOOK-1"}, token)[0] == 201
    assert len(call(base, "/products")[1]) == 20
    server.shutdown()
