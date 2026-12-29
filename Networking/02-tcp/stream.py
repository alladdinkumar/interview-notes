import socket
import struct
import threading


# @@ framing
def send_message(s, data):
    s.sendall(struct.pack("!I", len(data)) + data)      # 4 bytes of length, then the content


def receive_exactly(s, n):
    data = b""
    while len(data) < n:                                # recv may return less than asked for
        part = s.recv(n - len(data))
        if not part:
            raise ConnectionError("closed in the middle of a message")
        data += part
    return data


def receive_message(s):
    return receive_exactly(s, struct.unpack("!I", receive_exactly(s, 4))[0])
# @@ end


def pair():
    with socket.create_server(("127.0.0.1", 0)) as server:
        client = socket.create_connection(server.getsockname())
        return client, server.accept()[0]


a, b = pair()
a.sendall(b"first")
a.sendall(b"second")
a.shutdown(socket.SHUT_WR)                              # FIN: "I have nothing more to send"
received = b""
while part := b.recv(100):
    received += part
assert received == b"firstsecond"                       # the border between both is gone
b.sendall(b"still possible")                            # only one direction is closed
assert a.recv(100) == b"still possible"
a.close(), b.close()

a, b = pair()
big = b"x" * 3_000_000
threading.Thread(target=lambda: [send_message(a, m) for m in (b"one", b"", big)]).start()
assert [receive_message(b) for _ in range(3)] == [b"one", b"", big]
a.sendall(struct.pack("!I", 10) + b"only5")
a.close()
try:
    receive_message(b)
    raise SystemExit("must fail")
except ConnectionError:
    b.close()

# @@ math
# 1. How much must be under way to fill the line? Bandwidth x round trip
assert 1_000_000_000 / 8 * 0.1 == 12_500_000            # 1 Gbit/s, 100 ms: a window of 12.5 MB

# 2. Loss and distance together (Mathis): about MSS / RTT * 1.22 / sqrt(loss)
def mbit(rtt, loss):
    return 1460 * 8 / rtt * 1.22 / loss ** 0.5 / 1e6


assert round(mbit(rtt=0.001, loss=0.0001)) == 1425      # in the data centre
assert round(mbit(rtt=0.1, loss=0.0001)) == 14          # same loss, 100 ms away
assert round(mbit(rtt=0.1, loss=0.01), 1) == 1.4        # and with 1 per cent loss

# 3. New connections per second to one destination, with 60 s of TIME_WAIT
assert (60999 - 32768 + 1) // 60 == 470
# @@ end
print("all checks passed")
