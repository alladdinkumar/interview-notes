# @@ store
class Node:
    def __init__(self):
        self.up, self.data = True, {}           # key -> (version, value)


class Store:
    def __init__(self, n=3, r=2, w=2):
        self.nodes, self.r, self.w, self.version = [Node() for _ in range(n)], r, w, 0

    def put(self, key, value, only=None):
        """only: nodes that the message reaches in time."""
        reached = [n for n in (only or self.nodes) if n.up]
        self.version += 1                       # simplified: one place gives the version
        for node in reached:
            node.data[key] = (self.version, value)
        return len(reached) >= self.w           # False: the client must treat it as failed

    def get(self, key, ask=None):
        asked = [n for n in (ask or self.nodes) if n.up][:self.r]
        if len(asked) < self.r:
            raise TimeoutError("not enough nodes")
        newest = max(n.data.get(key, (0, None)) for n in asked)
        for node in asked:                      # read repair
            if node.data.get(key, (0, None)) < newest:
                node.data[key] = newest
        return newest[1]
# @@ end


# @@ check
s = Store(n=3, r=2, w=2)
a, b, c = s.nodes
assert s.put("price", 40)
assert s.put("price", 45, only=[a, b])          # c did not get it
assert s.get("price", ask=[b, c]) == 45         # R + W > N: the two groups overlap in b
assert c.data["price"][1] == 45                 # and c is repaired

fast = Store(n=3, r=1, w=1)
x, y, z = fast.nodes
fast.put("price", 40)
assert fast.put("price", 45, only=[x])
assert fast.get("price", ask=[z]) == 40         # quick, but old

a.up = b.up = False                             # two of three have failed
assert not s.put("price", 50)
try:
    s.get("price")
    raise SystemExit("must not answer")
except TimeoutError:
    pass
# @@ end
print("all checks passed")
