import random
from collections import deque


# @@ window-maximum
def max_sliding_window(a, k):
    out, window = [], deque()                   # indexes, their values fall
    for i, x in enumerate(a):
        while window and a[window[-1]] <= x:
            window.pop()                        # can never be the maximum again
        window.append(i)
        if window[0] <= i - k:
            window.popleft()                    # left the window
        if i >= k - 1:
            out.append(a[window[0]])
    return out


# @@ circular-queue
class CircularQueue:
    def __init__(self, capacity):
        self.items, self.head, self.size = [None] * capacity, 0, 0

    def push(self, x):
        if self.size == len(self.items):
            return False                        # full: the caller must wait
        self.items[(self.head + self.size) % len(self.items)] = x
        self.size += 1
        return True

    def pop(self):
        if self.size == 0:
            raise IndexError("empty")
        x, self.items[self.head] = self.items[self.head], None
        self.head = (self.head + 1) % len(self.items)
        self.size -= 1
        return x


# @@ queue-from-stacks
class QueueFromStacks:
    def __init__(self):
        self.incoming, self.outgoing = [], []

    def push(self, x):
        self.incoming.append(x)

    def pop(self):
        if not self.outgoing:                   # only when empty, or the order breaks
            while self.incoming:
                self.outgoing.append(self.incoming.pop())
        return self.outgoing.pop()


# @@ recent-calls
class RecentCounter:
    def __init__(self):
        self.times = deque()

    def ping(self, t):
        self.times.append(t)
        while self.times[0] < t - 3000:
            self.times.popleft()
        return len(self.times)
# @@ end


if __name__ == "__main__":
    assert max_sliding_window([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7] and max_sliding_window([4, 4], 1) == [4, 4]
    random.seed(1)
    circular, stacks, real = CircularQueue(3), QueueFromStacks(), deque()
    for n in range(2000):                       # random operations against a trusted queue
        if random.random() < 0.55:
            assert circular.push(n) == (len(real) < 3)
            if len(real) < 3:
                stacks.push(n)
                real.append(n)
        elif real:
            assert circular.pop() == stacks.pop() == real.popleft()
    for _ in range(200):
        a = [random.randint(0, 5) for _ in range(random.randint(1, 9))]
        k = random.randint(1, len(a))
        assert max_sliding_window(a, k) == [max(a[i:i + k]) for i in range(len(a) - k + 1)]
    r = RecentCounter()
    assert [r.ping(t) for t in (1, 100, 3001, 3002)] == [1, 2, 3, 3]
