import bisect
import hashlib

DELETED = object()


# @@ lsm
class Bloom:
    def __init__(self, keys, bits=2048):
        self.bits, self.value = bits, 0
        for k in keys:
            for place in self.places(k):
                self.value |= 1 << place

    def places(self, key):
        d = hashlib.sha256(key.encode()).digest()
        return [int.from_bytes(d[i:i + 4], "big") % self.bits for i in (0, 4, 8)]

    def maybe(self, key):
        return all(self.value >> p & 1 for p in self.places(key))


class LSM:
    def __init__(self, limit=100):
        self.limit, self.log, self.memory, self.files, self.file_reads = limit, [], {}, [], 0

    def put(self, key, value):
        self.log.append((key, value))               # 1. append to the log: survives a crash
        self.memory[key] = value                    # 2. into memory
        if len(self.memory) >= self.limit:          # 3. full: write a sorted file, never changed again
            self.files.insert(0, self.make_file(self.memory))
            self.memory, self.log = {}, []

    def make_file(self, data):
        keys = sorted(data)
        return keys, [data[k] for k in keys], Bloom(keys)

    def get(self, key):
        if key in self.memory:
            return None if self.memory[key] is DELETED else self.memory[key]
        for keys, values, bloom in self.files:      # newest first
            if not bloom.maybe(key):
                continue                            # certainly not in here
            self.file_reads += 1
            i = bisect.bisect_left(keys, key)
            if i < len(keys) and keys[i] == key:
                return None if values[i] is DELETED else values[i]
        return None

    def compact(self):
        merged = {}
        for keys, values, _ in reversed(self.files):        # old to new: the new one wins
            merged.update(zip(keys, values))
        self.files = [self.make_file({k: v for k, v in merged.items() if v is not DELETED})]
# @@ end


db, model = LSM(), {}
for i in range(1000):
    key = f"k{i * 7 % 300}"
    if i % 11 == 0:
        db.put(key, DELETED), model.pop(key, None)
    else:
        db.put(key, i), model.__setitem__(key, i)
everything = [f"k{i}" for i in range(400)]
assert [db.get(k) for k in everything] == [model.get(k) for k in everything]     # same as a dictionary
assert len(db.files) > 5
db.compact()
assert len(db.files) == 1 and [db.get(k) for k in everything] == [model.get(k) for k in everything]
db.file_reads = 0
[db.get(f"missing{i}") for i in range(1000)]
assert db.file_reads < 200                                                      # the filter saves most reads
print("all checks passed")
