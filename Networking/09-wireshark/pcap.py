import io
import struct
from collections import namedtuple

Segment = namedtuple("Segment", "time src dst seq size")


# @@ pcap
def write_pcap(segments):
    out = struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 101)           # 101: starts with the IP header
    for s in segments:
        tcp = struct.pack("!HHIIBBHHH", s.src, s.dst, s.seq, 0, 0x50, 0x18, 65535, 0, 0) + b"x" * s.size
        ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp), 0, 0, 64, 6, 0, bytes(4), bytes(4))
        out += struct.pack("<IIII", int(s.time), round(s.time % 1 * 1e6), len(ip + tcp), len(ip + tcp)) + ip + tcp
    return out


def read_pcap(data):
    file = io.BytesIO(data)
    assert struct.unpack("<I", file.read(24)[:4])[0] == 0xA1B2C3D4, "not a pcap file"
    while head := file.read(16):
        seconds, micros, size, _ = struct.unpack("<IIII", head)
        packet = file.read(size)
        tcp = packet[(packet[0] & 15) * 4:]
        src, dst, seq = struct.unpack("!HHI", tcp[:8])
        yield Segment(seconds + micros / 1e6, src, dst, seq, len(tcp) - (tcp[12] >> 4) * 4)
# @@ end


# @@ analyse
def analyse(segments, server=443):
    seen, repeats, answers, asked = set(), [], [], None
    for s in segments:
        if s.size and (s.src, s.seq) in seen:
            repeats.append(s)                           # same bytes again: it was lost or not confirmed
            continue
        seen.add((s.src, s.seq))
        if s.dst == server:
            asked = s.time
        elif asked is not None:
            answers.append(round(s.time - asked, 3))    # from the request to the first data
            asked = None
    return repeats, answers
# @@ end


capture = write_pcap([
    Segment(1.000, 51000, 443, 1, 300), Segment(1.020, 443, 51000, 1, 1400), Segment(1.021, 443, 51000, 1401, 1400),
    Segment(1.250, 443, 51000, 1401, 1400),             # repeated after 229 ms
    Segment(2.000, 51000, 443, 301, 200), Segment(4.100, 443, 51000, 2801, 500),
])
repeats, answers = analyse(read_pcap(capture))
assert [(r.seq, r.time) for r in repeats] == [(1401, 1.25)]
assert answers == [0.02, 2.1]                           # the second answer took 2.1 s: the server was thinking
print("all checks passed")
