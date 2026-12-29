from collections import deque


# @@ bucket
class TokenBucket:
    def __init__(self, rate, capacity):
        self.rate, self.capacity, self.tokens, self.at = rate, capacity, capacity, 0.0

    def allow(self, now):
        self.tokens = min(self.capacity, self.tokens + (now - self.at) * self.rate)     # refill
        self.at = now
        if self.tokens < 1:
            return False
        self.tokens -= 1
        return True

    def retry_after(self):
        return max(0.0, (1 - self.tokens) / self.rate)
# @@ end


# @@ windows
class FixedWindow:
    def __init__(self, limit, seconds):
        self.limit, self.seconds, self.window, self.count = limit, seconds, None, 0

    def allow(self, now):
        window = now // self.seconds
        if window != self.window:
            self.window, self.count = window, 0
        self.count += 1
        return self.count <= self.limit


class SlidingLog:
    def __init__(self, limit, seconds):
        self.limit, self.seconds, self.times = limit, seconds, deque()

    def allow(self, now):
        while self.times and self.times[0] <= now - self.seconds:
            self.times.popleft()                        # too old
        if len(self.times) >= self.limit:
            return False
        self.times.append(now)
        return True
# @@ end


# @@ check
edge = [59.5] * 100 + [60.5] * 100                      # around the change of the minute
assert sum(map(FixedWindow(100, 60).allow, edge)) == 200        # double the limit within one second!
assert sum(map(SlidingLog(100, 60).allow, edge)) == 100

bucket = TokenBucket(rate=10, capacity=20)
assert sum(bucket.allow(0) for _ in range(50)) == 20            # burst up to the capacity
assert bucket.retry_after() == 0.1
assert sum(bucket.allow(1.0) for _ in range(50)) == 10          # then 10 per second
assert sum(bucket.allow(100) for _ in range(50)) == 20          # never more than the capacity
# @@ end
print("all checks passed")
