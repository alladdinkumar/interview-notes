import ipaddress
import struct


def checksum(data):
    total = sum(struct.unpack(f"!{len(data) // 2}H", data))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


# @@ packet
def build(src, dst, src_port, dst_port, data, ttl=64):
    tcp = struct.pack("!HHIIBBHHH", src_port, dst_port, 1000, 0, 5 << 4, 0x18, 65535, 0, 0) + data
    ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp), 1, 0, ttl, 6, 0,          # 6 = TCP
                     ipaddress.ip_address(src).packed, ipaddress.ip_address(dst).packed)
    ip = ip[:10] + struct.pack("!H", checksum(ip)) + ip[12:]
    ethernet = bytes.fromhex("aabbccddeeff" "112233445566" "0800")      # to, from, type IPv4
    return ethernet + ip + tcp                                          # each layer wraps the next


def read(frame):
    ip = frame[14:]                                     # after 14 bytes of Ethernet
    header = (ip[0] & 15) * 4                           # its length is given in units of 4 bytes
    assert checksum(ip[:header]) == 0, "IP header damaged"
    tcp = ip[header:]
    src_port, dst_port = struct.unpack("!HH", tcp[:4])
    return {"src": f"{ipaddress.ip_address(ip[12:16])}:{src_port}", "dst": f"{ipaddress.ip_address(ip[16:20])}:{dst_port}",
            "ttl": ip[8], "data": tcp[(tcp[12] >> 4) * 4:]}
# @@ end


frame = build("10.0.0.5", "10.0.1.9", 51000, 80, b"GET / HTTP/1.1\r\n\r\n")
assert len(frame) == 14 + 20 + 20 + 18
assert read(frame) == {"src": "10.0.0.5:51000", "dst": "10.0.1.9:80", "ttl": 64, "data": b"GET / HTTP/1.1\r\n\r\n"}
damaged = frame[:22] + b"\x01" + frame[23:]             # the TTL is changed on the way
try:
    read(damaged)
    raise SystemExit("must fail")
except AssertionError as e:
    assert "damaged" in str(e)

# @@ subnets
net = ipaddress.ip_network("192.168.10.64/26")
assert str(net.netmask) == "255.255.255.192" and net.num_addresses - 2 == 62
assert (str(net[1]), str(net[-2]), str(net.broadcast_address)) == ("192.168.10.65", "192.168.10.126", "192.168.10.127")
assert ipaddress.ip_address("192.168.10.130") not in net            # needs the gateway
assert [str(n) for n in ipaddress.ip_network("10.0.0.0/24").subnets(new_prefix=26)][:2] == ["10.0.0.0/26", "10.0.0.64/26"]
# @@ end
print("all checks passed")
