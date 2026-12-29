import random
import re
import threading
import time
from collections import Counter, defaultdict


# @@ percentile
def percentile(values, p):
    """Nearest rank, p is a whole number from 1 to 100."""
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    rank = -(-p * len(ordered) // 100)          # rounded up, without floating point
    return ordered[rank - 1]


# @@ log-summary
LINE = re.compile(r"\S+ ([A-Z]+) (\S+) (\d{3}) (\d+)ms")      # 2026-12-29T10:00:01 GET /orders?page=2 200 35ms


def summarise(lines):
    times, errors, bad = defaultdict(list), Counter(), 0
    for line in lines:                          # works for a file of any size, line by line
        m = LINE.fullmatch(line.strip())
        if not m:
            bad += 1                            # counted, never hidden
            continue
        method, path, status, ms = m.groups()
        key = f"{method} {path.partition('?')[0]}"
        times[key].append(int(ms))
        errors[key] += int(status) >= 500
    return {k: {"count": len(t), "errors": errors[k], "p95": percentile(t, 95)} for k, t in times.items()}, bad


# @@ retry
def retry(call, attempts=4, base=0.2, limit=5.0, retry_on=(ConnectionError, TimeoutError), sleep=time.sleep):
    for n in range(attempts):
        try:
            return call()
        except retry_on:                        # everything else goes straight to the caller
            if n == attempts - 1:
                raise                           # the last error, not a new one
            sleep(random.uniform(0, min(limit, base * 2 ** n)))     # full jitter


# @@ rate-limit
class TokenBucket:
    def __init__(self, per_second, burst, clock=time.monotonic):
        self.rate, self.burst, self.clock = per_second, burst, clock
        self.tokens, self.last, self.lock = burst, clock(), threading.Lock()

    def allow(self):
        with self.lock:
            now = self.clock()
            self.tokens = min(self.burst, self.tokens + (now - self.last) * self.rate)
            self.last = now
            if self.tokens < 1:
                return False
            self.tokens -= 1
            return True


# @@ compare-records
def compare(expected, actual):
    """Both are {key: record}. Three clear lists, not only 'not equal'."""
    both = expected.keys() & actual.keys()
    return {
        "missing": sorted(expected.keys() - actual.keys()),
        "extra": sorted(actual.keys() - expected.keys()),
        "changed": {k: (expected[k], actual[k]) for k in sorted(both) if expected[k] != actual[k]},
    }
# @@ end


if __name__ == "__main__":
    hundred = list(range(100, 0, -1))
    assert [percentile(hundred, p) for p in (1, 50, 95, 99, 100)] == [1, 50, 95, 99, 100]
    assert percentile([7], 99) == 7 and percentile([1, 2, 3, 4], 50) == 2

    log = ["t GET /orders?page=1 200 10ms", "t GET /orders?page=2 503 90ms", "t POST /orders 201 40ms", "", "broken line", "t GET /x 200 fast"]
    result, bad = summarise(log)
    assert result == {"GET /orders": {"count": 2, "errors": 1, "p95": 90}, "POST /orders": {"count": 1, "errors": 0, "p95": 40}} and bad == 3

    waits, answers = [], [TimeoutError(), ConnectionError(), "ok"]

    def flaky():
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    assert retry(flaky, sleep=waits.append) == "ok" and len(waits) == 2 and waits[0] <= 0.2 and waits[1] <= 0.4
    for error, calls in ((TimeoutError, 4), (ValueError, 1)):
        answers, waits = [error() for _ in range(9)], []
        try:
            retry(flaky, sleep=waits.append)
            assert False
        except error:
            assert 9 - len(answers) == calls and len(waits) == calls - 1

    now = 0.0
    bucket = TokenBucket(per_second=2, burst=3, clock=lambda: now)
    assert [bucket.allow() for _ in range(4)] == [True, True, True, False]
    now = 0.5                                   # half a second: one new token
    assert [bucket.allow() for _ in range(2)] == [True, False]
    now = 100.0                                 # never more than the burst
    assert sum(bucket.allow() for _ in range(10)) == 3

    assert compare({1: "a", 2: "b", 3: "c"}, {2: "b", 3: "x", 4: "d"}) == {"missing": [1], "extra": [4], "changed": {3: ("c", "x")}}
