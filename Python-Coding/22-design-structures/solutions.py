import random
import threading
from bisect import bisect_right
from collections import OrderedDict, defaultdict, deque


# @@ lru
class Node:
    __slots__ = ("key", "value", "before", "after")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.before = self.after = self


class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.where, self.ring = capacity, {}, Node()   # ring.after is the newest

    def _unlink(self, node):
        node.before.after, node.after.before = node.after, node.before

    def _to_front(self, node):
        node.before, node.after = self.ring, self.ring.after
        node.after.before = self.ring.after = node

    def get(self, key):
        node = self.where.get(key)
        if node is None:
            return -1
        self._unlink(node)
        self._to_front(node)
        return node.value

    def put(self, key, value):
        node = self.where.get(key)
        if node:
            node.value = value
            self._unlink(node)
        else:
            if len(self.where) == self.capacity:
                oldest = self.ring.before
                self._unlink(oldest)
                del self.where[oldest.key]      # out of BOTH structures
            node = self.where[key] = Node(key, value)
        self._to_front(node)


# @@ random-set
class RandomizedSet:
    def __init__(self):
        self.items, self.place = [], {}         # place[value] is its index in items

    def insert(self, x):
        if x in self.place:
            return False
        self.place[x] = len(self.items)
        self.items.append(x)
        return True

    def remove(self, x):
        if x not in self.place:
            return False
        gap, last = self.place[x], self.items[-1]
        self.items[gap], self.place[last] = last, gap     # the last one fills the gap
        self.items.pop()
        del self.place[x]                       # after the line above: x may be the last one
        return True

    def get_random(self):
        return random.choice(self.items)


# @@ time-store
class TimeMap:
    def __init__(self):
        self.times, self.values = defaultdict(list), defaultdict(list)

    def set(self, key, value, time):            # times arrive in rising order
        self.times[key].append(time)
        self.values[key].append(value)

    def get(self, key, time):
        i = bisect_right(self.times.get(key, []), time)
        return self.values[key][i - 1] if i else ""


# @@ blocking-queue
class BlockingQueue:
    def __init__(self, capacity):
        self.items, self.capacity, self.closed = deque(), capacity, False
        lock = threading.Lock()
        self.not_empty, self.not_full = threading.Condition(lock), threading.Condition(lock)

    def put(self, item):
        with self.not_full:
            while len(self.items) == self.capacity and not self.closed:     # a loop, not "if"
                self.not_full.wait()
            if self.closed:
                raise RuntimeError("queue is closed")
            self.items.append(item)
            self.not_empty.notify()

    def get(self):
        """The next item, or None when the queue is closed and empty."""
        with self.not_empty:
            while not self.items and not self.closed:
                self.not_empty.wait()
            if not self.items:
                return None
            self.not_full.notify()
            return self.items.popleft()

    def close(self):
        with self.not_empty:
            self.closed = True
            self.not_empty.notify_all()
            self.not_full.notify_all()
# @@ end


if __name__ == "__main__":
    random.seed(1)
    cache, simple = LRUCache(3), OrderedDict()
    for n in range(3000):                       # compared with the ten-line version
        key = random.randrange(6)
        if random.random() < 0.5:
            cache.put(key, n)
            simple[key] = n
            simple.move_to_end(key)
            if len(simple) > 3:
                simple.popitem(last=False)
        else:
            if key in simple:
                simple.move_to_end(key)
            assert cache.get(key) == simple.get(key, -1)
        assert cache.where.keys() == simple.keys()
    s, real = RandomizedSet(), set()
    for _ in range(3000):
        x = random.randrange(8)
        if random.random() < 0.5:
            assert s.insert(x) == (x not in real)
            real.add(x)
        else:
            assert s.remove(x) == (x in real)
            real.discard(x)
        assert set(s.items) == real and all(s.items[i] == v for v, i in s.place.items())
        assert not real or s.get_random() in real
    t = TimeMap()
    t.set("a", "x", 1)
    t.set("a", "y", 4)
    assert [t.get("a", n) for n in (0, 1, 3, 4, 9)] == ["", "x", "x", "y", "y"] and t.get("b", 1) == ""

    q, got = BlockingQueue(2), []
    consumers = [threading.Thread(target=lambda: got.extend(iter(q.get, None)), daemon=True) for _ in range(3)]
    producers = [threading.Thread(target=lambda k=k: [q.put(k * 100 + i) for i in range(100)], daemon=True) for k in range(3)]
    for th in consumers + producers:
        th.start()
    for th in producers:
        th.join(20)
    q.close()
    for th in consumers:
        th.join(20)
        assert not th.is_alive(), "a consumer still waits"
    assert sorted(got) == list(range(300))      # each item exactly once
