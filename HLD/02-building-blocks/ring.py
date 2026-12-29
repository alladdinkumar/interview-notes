import bisect
import hashlib


# @@ ring
def position(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


class Ring:
    def __init__(self, servers, points=200):            # many points per server: more even
        self.ring = sorted((position(f"{s}#{i}"), s) for s in servers for i in range(points))

    def server(self, key):
        i = bisect.bisect(self.ring, (position(key), ""))
        return self.ring[i % len(self.ring)][1]         # the next point clockwise
# @@ end


# @@ check
keys = [f"user:{i}" for i in range(20_000)]
before, after = Ring("ABCD"), Ring("ABCDE")

moved = sum(before.server(k) != after.server(k) for k in keys) / len(keys)
assert 0.15 < moved < 0.25                              # about one in five, all to the new server
assert all(after.server(k) == "E" for k in keys if before.server(k) != after.server(k))

moved_modulo = sum(position(k) % 4 != position(k) % 5 for k in keys) / len(keys)
assert moved_modulo > 0.75                              # with % almost everything moves
# @@ end

share = [sum(before.server(k) == s for k in keys) / len(keys) for s in "ABCD"]
assert max(share) < 0.32 and min(share) > 0.18
print("all checks passed")
