"""Percentiles, tails and coordinated omission."""
import math
import statistics


# @@ percentile
def percentile(values, p):
    """Nearest-rank: the smallest value with at least p% of values at or below it."""
    if not values or not 0 < p <= 100:
        raise ValueError("need values, and 0 < p <= 100")
    ordered = sorted(values)
    return ordered[math.ceil(p * len(ordered) / 100) - 1]
# @@ end


# @@ omission
def measure(send_every_ms, duration_ms, freeze_at, freeze_ms, waits_for_reply):
    """The server answers in 1 ms, except that it is frozen once for freeze_ms."""
    samples, now = [], 0
    while now < duration_ms:
        frozen = freeze_at <= now < freeze_at + freeze_ms
        took = (freeze_at + freeze_ms - now) if frozen else 1
        samples.append(took)
        # A tool that waits sends nothing during the freeze. An honest one keeps to its schedule.
        now += max(send_every_ms, took) if waits_for_reply else send_every_ms
    return samples
# @@ end


if __name__ == "__main__":
    assert percentile(list(range(1, 21)), 95) == 19
    assert percentile([7], 99) == 7 and percentile([3, 1, 2], 50) == 2 and percentile([3, 1, 2], 100) == 3
    slow = [100] * 9 + [5000]
    assert statistics.mean(slow) == 590 and statistics.median(slow) == 100
    assert round(1 - 0.99 ** 20, 2) == 0.18

    waiting = measure(10, 10_000, 5_000, 1_000, waits_for_reply=True)
    honest = measure(10, 10_000, 5_000, 1_000, waits_for_reply=False)
    assert (len(waiting), len(honest)) == (901, 1000)
    assert waiting.count(1000) == 1 and sum(s > 1 for s in honest) == 100
    assert percentile(waiting, 99) == 1
    assert percentile(honest, 99) == 900
