import ipaddress
import socket
import struct
import threading


# @@ dns
def question(name, kind=1, number=0x1234):
    header = struct.pack("!HHHHHH", number, 0x0100, 1, 0, 0, 0)         # 0x0100: please recursive
    labels = b"".join(bytes([len(p)]) + p.encode() for p in name.split("."))
    return header + labels + b"\0" + struct.pack("!HH", kind, 1)        # kind 1 = A, class 1 = internet


def read_answer(message):
    _, flags, _, answers = struct.unpack("!HHHH", message[:8])
    if flags & 15:
        return {0: "ok", 2: "SERVFAIL", 3: "NXDOMAIN"}[flags & 15]
    i = message.index(b"\0", 12) + 5                                    # skip the repeated question
    found = []
    for _ in range(answers):
        kind, _, ttl, size = struct.unpack("!HHIH", message[i + 2:i + 12])
        if kind == 1:
            found.append((str(ipaddress.ip_address(message[i + 12:i + 12 + size])), ttl))
        i += 12 + size
    return found
# @@ end


def small_server(records):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))

    def serve():
        while True:
            try:
                query, sender = s.recvfrom(512)
            except OSError:
                return
            i, labels = 12, []
            while query[i]:
                labels.append(query[i + 1:i + 1 + query[i]].decode())
                i += 1 + query[i]
            addresses = records.get(".".join(labels), [])
            head = query[:2] + struct.pack("!HHHHH", 0x8180 if addresses else 0x8183, 1, len(addresses), 0, 0)
            body = b"".join(b"\xc0\x0c" + struct.pack("!HHIH", 1, 1, 60, 4) + ipaddress.ip_address(a).packed for a in addresses)
            s.sendto(head + query[12:i + 5] + body, sender)
    threading.Thread(target=serve, daemon=True).start()
    return s


def resolve(name, server):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(2)                                                 # UDP: the answer may never come
        s.sendto(question(name), server)
        return read_answer(s.recv(512))


server = small_server({"shop.example": ["10.0.0.1", "10.0.0.2"]})
assert resolve("shop.example", server.getsockname()) == [("10.0.0.1", 60), ("10.0.0.2", 60)]
assert resolve("nothing.example", server.getsockname()) == "NXDOMAIN"
server.close()
print("all checks passed")
