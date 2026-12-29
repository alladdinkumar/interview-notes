import hashlib
from collections import defaultdict


# @@ autocomplete
class Autocomplete:
    """Work at building time, so that answering is a single look-up."""
    def __init__(self, counts, k=3):
        self.best = defaultdict(list)
        for text in sorted(counts, key=lambda t: (-counts[t], t)):      # most frequent first
            for end in range(1, len(text) + 1):
                if len(self.best[text[:end]]) < k:
                    self.best[text[:end]].append(text)

    def suggest(self, prefix):
        return self.best.get(prefix.lower().strip(), [])
# @@ end


# @@ snowflake
class Snowflake:
    """41 bits time in ms, 10 bits machine, 12 bits counter: 4,096 IDs per ms and machine."""
    def __init__(self, machine, clock):
        self.machine, self.clock, self.last, self.count = machine, clock, -1, 0

    def next(self):
        now = max(self.clock(), self.last)              # clock went back: stay at the last time
        self.count = (self.count + 1) % 4096 if now == self.last else 0
        if now == self.last and self.count == 0:
            now += 1                                    # used up: take the next millisecond
        self.last = now
        return now << 22 | self.machine << 12 | self.count
# @@ end


# @@ nearby
class Nearby:
    def __init__(self, size=0.01):                      # about 1.1 km
        self.size, self.cells, self.position = size, defaultdict(set), {}

    def cell(self, lat, lon):
        return int(lat // self.size), int(lon // self.size)

    def move(self, driver, lat, lon):
        if driver in self.position:
            self.cells[self.cell(*self.position[driver])].discard(driver)
        self.position[driver] = (lat, lon)
        self.cells[self.cell(lat, lon)].add(driver)

    def search(self, lat, lon):
        x, y = self.cell(lat, lon)                      # own cell AND the eight neighbours
        found = {d for i in (-1, 0, 1) for j in (-1, 0, 1) for d in self.cells.get((x + i, y + j), ())}
        return sorted(found, key=lambda d: (self.position[d][0] - lat) ** 2 + (self.position[d][1] - lon) ** 2)
# @@ end


# @@ chunks
def chunks(data, size=4):
    parts = [data[i:i + size] for i in range(0, len(data), size)]
    return [(hashlib.sha256(p).hexdigest(), p) for p in parts]


def upload(data, server):
    """Send only parts the server does not have. Returns the plan of the file and the bytes sent."""
    sent = 0
    for name, part in chunks(data):
        if name not in server:
            server[name], sent = part, sent + len(part)
    return [name for name, _ in chunks(data)], sent
# @@ end


a = Autocomplete({"lamp": 90, "laptop": 200, "laptop bag": 50, "lake": 10, "ladder": 60})
assert a.suggest("La") == ["laptop", "lamp", "ladder"] and a.suggest("lap") == ["laptop", "laptop bag"]
assert a.suggest("x") == []

times = iter([5] * 5000 + [3] * 10)                     # 5,000 in one ms, then the clock goes back
s = Snowflake(machine=7, clock=lambda: next(times))
ids = [s.next() for _ in range(5010)]
assert ids == sorted(set(ids)) and ids[0] >> 12 & 1023 == 7 and ids[-1] >> 22 == 6

n = Nearby()
n.move("d1", 12.9716, 77.5946), n.move("d2", 12.9720, 77.6001), n.move("d3", 13.2, 77.7)
assert n.search(12.9718, 77.5999) == ["d2", "d1"]       # d2 is beyond the cell border, still found
n.move("d2", 13.2, 77.7)
assert n.search(12.9718, 77.5999) == ["d1"]

server = {}
plan, first = upload(b"aaaabbbbccccdddd", server)
plan, second = upload(b"aaaabbbbXXXXdddd", server)
assert (first, second) == (16, 4) and b"".join(server[c] for c in plan) == b"aaaabbbbXXXXdddd"
print("all checks passed")
