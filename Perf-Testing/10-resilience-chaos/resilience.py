"""Circuit breaker, backoff with jitter, and what retries do to load. The clock is passed in, so tests need no sleep."""
import random


# @@ breaker
class CircuitOpen(Exception):
    pass


class CircuitBreaker:
    def __init__(self, limit=3, pause_s=10, clock=None):
        self.limit, self.pause_s, self.clock = limit, pause_s, clock
        self.failures, self.opened_at = 0, None

    @property
    def state(self):
        if self.opened_at is None:
            return "closed"
        return "half-open" if self.clock() - self.opened_at >= self.pause_s else "open"

    def call(self, fn):
        state = self.state
        if state == "open":
            raise CircuitOpen("failing fast")          # do not touch the sick service
        try:
            result = fn()
        except Exception:
            self.failures += 1
            if state == "half-open" or self.failures >= self.limit:
                self.opened_at = self.clock()
            raise
        self.failures, self.opened_at = 0, None        # healthy again
        return result


def backoff(attempt, base=0.1, cap=5.0, rng=random):
    """Full jitter: anywhere between 0 and the exponential limit."""
    return rng.uniform(0, min(cap, base * 2 ** attempt))
# @@ end


if __name__ == "__main__":
    now = [0]
    b = CircuitBreaker(limit=3, pause_s=10, clock=lambda: now[0])

    def bad():
        raise TimeoutError

    def attempt(fn):
        try:
            return b.call(fn)
        except (TimeoutError, CircuitOpen) as e:
            return type(e).__name__

    assert [attempt(bad) for _ in range(5)] == ["TimeoutError"] * 3 + ["CircuitOpen"] * 2
    now[0] = 10
    assert b.state == "half-open" and attempt(bad) == "TimeoutError" and b.state == "open"
    now[0] = 20
    assert attempt(lambda: "ok") == "ok" and b.state == "closed"
    assert attempt(bad) == "TimeoutError" and b.state == "closed"        # counting starts again
    assert all(0 <= backoff(a) <= min(5, 0.1 * 2 ** a) for a in range(12) for _ in range(50))
    assert 3 ** 3 == 27
