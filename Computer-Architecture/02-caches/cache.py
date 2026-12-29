from collections import OrderedDict


# @@ cache
class Cache:
    def __init__(self, size=32 * 1024, line=64, ways=8):
        self.line, self.ways = line, ways
        self.sets = [OrderedDict() for _ in range(size // (line * ways))]
        self.hits = self.misses = 0

    def read(self, address):
        number = address // self.line                   # which line in memory?
        index, tag = number % len(self.sets), number // len(self.sets)
        chosen = self.sets[index]
        if tag in chosen:
            self.hits += 1
            chosen.move_to_end(tag)                     # used just now
            return True
        self.misses += 1
        if len(chosen) == self.ways:
            chosen.popitem(last=False)                  # the one not used for longest goes
        chosen[tag] = True
        return False


def miss_rate(addresses, **options):
    cache = Cache(**options)
    for a in addresses:
        cache.read(a)
    return cache.misses / (cache.hits + cache.misses)
# @@ end


# @@ experiments
assert len(Cache().sets) == 64                          # 32 KB / (8 ways x 64 bytes)

n, size = 256, 4                                        # matrix 256 x 256 with 4 bytes each: 256 KB
rows = [(r * n + c) * size for r in range(n) for c in range(n)]
columns = [(r * n + c) * size for c in range(n) for r in range(n)]
assert miss_rate(rows) == 1 / 16                        # one miss, then 15 hits in the same line
assert miss_rate(columns) == 1                          # every single access misses

fits = [a for _ in range(10) for a in range(0, 32 * 1024, 64)]
too_big = [a for _ in range(10) for a in range(0, 36 * 1024, 64)]
assert miss_rate(fits) == 0.1                           # only the first of ten rounds
assert miss_rate(too_big) > 0.5                         # 4 KB more, and it collapses

conflict = [way * 4096 for _ in range(100) for way in range(9)]     # 9 lines, all in set 0
assert miss_rate(conflict) == 1                         # although the cache is almost empty
assert miss_rate(conflict, ways=16) < 0.02
# @@ end


def amat(hit, rate, penalty):
    return hit + rate * penalty


assert amat(1, 0.05, 100) == 6 and amat(1, 0.02, 100) == 3
print("all checks passed")
