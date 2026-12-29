import os
import socket
import tempfile
import threading
from time import perf_counter

# @@ fsync
def writes_per_second(sync, n=60):
    with tempfile.NamedTemporaryFile(buffering=0) as f:
        start = perf_counter()
        for _ in range(n):
            f.write(b"x" * 4096)            # is now in the page cache, in RAM
            if sync:
                os.fsync(f.fileno())        # wait until the disk has it
        return n / (perf_counter() - start)


cached, safe = writes_per_second(sync=False), writes_per_second(sync=True)
assert cached > safe                        # often by a factor of 100 and more
# @@ end


def echo_server():
    server = socket.create_server(("127.0.0.1", 0))

    def serve():
        connection, _ = server.accept()
        with connection:
            while data := connection.recv(65536):
                connection.sendall(data)
    threading.Thread(target=serve, daemon=True).start()
    return socket.create_connection(server.getsockname())


def receive(s, n):
    while n:
        n -= len(s.recv(n))


# @@ pipeline
def one_by_one(s, n):                       # each request waits for the answer before
    for _ in range(n):
        s.sendall(b"ping")
        receive(s, 4)


def pipelined(s, n):                        # all are under way at once
    s.sendall(b"ping" * n)
    receive(s, 4 * n)
# @@ end


def rate(f, n=2000):
    with echo_server() as s:
        start = perf_counter()
        f(s, n)
        return n / (perf_counter() - start)


slow, fast = rate(one_by_one), rate(pipelined)
print(f"writes/s: cached {cached:,.0f}, with fsync {safe:,.0f}. requests/s: one by one {slow:,.0f}, pipelined {fast:,.0f}")
assert fast > 3 * slow
