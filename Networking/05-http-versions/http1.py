import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Shop(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        body = self.path.encode()
        tag = '"v1"'
        same = self.headers.get("If-None-Match") == tag
        self.send_response(304 if same else 200)
        self.send_header("ETag", tag)
        self.send_header("Content-Length", "0" if same else str(len(body)))
        self.end_headers()
        if not same:
            self.wfile.write(body)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Shop)
threading.Thread(target=server.serve_forever, daemon=True).start()


# @@ http1
def get(file, path, **headers):
    lines = [f"GET {path} HTTP/1.1", "Host: shop.example"] + [f"{k.replace('_', '-')}: {v}" for k, v in headers.items()]
    file.write(("\r\n".join(lines) + "\r\n\r\n").encode())          # an empty line ends the headers
    file.flush()
    status = int(file.readline().split()[1])
    answer = {}
    while line := file.readline().strip():
        name, value = line.decode().split(": ", 1)
        answer[name.lower()] = value
    return status, answer, file.read(int(answer["content-length"]))     # only the length shows the end


with socket.create_connection(server.server_address) as s:
    with s.makefile("rwb") as connection:
        assert get(connection, "/a")[2] == b"/a"
        status, headers, _ = get(connection, "/b")                      # same connection: keep-alive
        assert get(connection, "/b", If_None_Match=headers["etag"])[0] == 304   # not changed, no content
# @@ end
server.shutdown()
print("all checks passed")
