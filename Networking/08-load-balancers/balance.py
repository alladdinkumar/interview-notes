import bisect
import hashlib
import heapq
import random


# @@ methods
def round_robin(busy, i, rng):
    return i % len(busy)


def least_connections(busy, i, rng):
    return min(range(len(busy)), key=busy.__getitem__)


def two_choices(busy, i, rng):                          # look at only two, take the better one
    a, b = rng.sample(range(len(busy)), 2)
    return a if busy[a] <= busy[b] else b
# @@ end


def p99(method, speed=(1, 1, 1, 1, 0.5), requests=20_000, seed=2):
    """Each server works on 8 requests at once, the others wait. Returns the 99th percentile of the time."""
    rng, now = random.Random(seed), 0.0
    slots = [[0.0] * 8 for _ in speed]
    busy, ends, times = [0] * len(speed), [], []
    for i in range(requests):
        now += rng.expovariate(12)                      # arrivals: about 93 per cent of what all can do
        while ends and ends[0][0] <= now:
            busy[heapq.heappop(ends)[1]] -= 1
        s = method(busy, i, rng)
        work = (10 if rng.random() < 0.2 else 1) / speed[s]
        end = max(now, heapq.heappop(slots[s])) + work
        heapq.heappush(slots[s], end)
        heapq.heappush(ends, (end, s))
        busy[s] += 1
        times.append(end - now)
    return sorted(times)[int(requests * 0.99)]


# @@ result
result = {m.__name__: p99(m) for m in (round_robin, least_connections, two_choices)}
assert result["least_connections"] < result["two_choices"] < result["round_robin"] / 10
# @@ end


# @@ hashing
class Ring:
    def __init__(self, servers, points=200):            # many points per server make it even
        self.ring = sorted((self.hash(f"{s}#{i}"), s) for s in servers for i in range(points))

    @staticmethod
    def hash(text):
        return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")

    def server(self, key):                              # the next point clockwise
        i = bisect.bisect(self.ring, (self.hash(key),)) % len(self.ring)
        return self.ring[i][1]


keys = [f"user{i}" for i in range(5000)]
before, after = Ring("ABCDE"), Ring("ABCD")             # server E fails
moved = sum(before.server(k) != after.server(k) for k in keys) / len(keys)
assert 0.12 < moved < 0.28                              # about one fifth: only the keys of E
simple = sum(Ring.hash(k) % 5 != Ring.hash(k) % 4 for k in keys) / len(keys)
assert simple > 0.75                                    # with % n almost everything moves
# @@ end
print({k: round(v, 1) for k, v in result.items()}, f"moved {moved:.0%}, with modulo {simple:.0%}")
