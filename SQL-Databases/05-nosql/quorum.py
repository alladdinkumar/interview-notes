import random


# @@ quorum
class Store:
    def __init__(self, copies=3):
        self.nodes = [{} for _ in range(copies)]        # each node: key -> (version, value)
        self.version = 0

    def write(self, key, value, w):
        self.version += 1
        for node in random.sample(self.nodes, w):       # only w nodes are up to date now
            node[key] = (self.version, value)

    def read(self, key, r):
        answers = [node.get(key, (0, None)) for node in random.sample(self.nodes, r)]
        return max(answers, key=lambda a: a[0])[1]      # the newest version wins


def old_reads(w, r, rounds=2000):
    store, old = Store(), 0
    for i in range(rounds):
        store.write("stock", i, w)
        old += store.read("stock", r) != i
    return old / rounds


random.seed(1)
assert old_reads(w=2, r=2) == 0                         # 2 + 2 > 3: always the newest
assert old_reads(w=3, r=1) == 0                         # fast reads, writes need all nodes
assert 0.6 < old_reads(w=1, r=1) < 0.73                 # fast, but two of three reads are old
# @@ end


class Clock:
    now = 0.0


# @@ cache
class CachedProducts:
    def __init__(self, load, clock, ttl=60):
        self.load, self.clock, self.ttl, self.cache = load, clock, ttl, {}

    def get(self, key):
        value, expires = self.cache.get(key, (None, 0))
        if self.clock.now >= expires:                   # missing or too old: ask the database
            value = self.load(key)
            self.cache[key] = (value, self.clock.now + self.ttl)
        return value

    def changed(self, key):                             # after a write: delete, do not update
        self.cache.pop(key, None)
# @@ end


database, calls = {"pen": 40}, []
products = CachedProducts(lambda k: calls.append(k) or database[k], Clock)
assert [products.get("pen"), products.get("pen"), len(calls)] == [40, 40, 1]
database["pen"] = 45
assert products.get("pen") == 40                        # old, as long as nobody tells the cache
products.changed("pen")
assert products.get("pen") == 45
database["pen"], Clock.now = 50, 61
assert products.get("pen") == 50 and len(calls) == 3
print("all checks passed")
