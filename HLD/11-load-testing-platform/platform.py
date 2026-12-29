# @@ divide
def divide(rate, generators, users):
    """Share of the rate and of the test accounts for each generator. Nothing lost, nothing double."""
    base, rest = divmod(rate, generators)
    return [{"rate": base + (i < rest), "users": users[i::generators]} for i in range(generators)]


def planned_times(start, rate, seconds):
    return [start + i / rate for i in range(int(rate * seconds))]       # open model: fixed in advance
# @@ end


# @@ merge
def bucket(ms):
    return round(ms, -1) if ms >= 100 else round(ms)                    # fine for small, coarse for large values


def merge(histograms):
    total = {}
    for h in histograms:
        for value, n in h.items():
            total[value] = total.get(value, 0) + n
    return total


def percentile(histogram, p):
    left = p * sum(histogram.values())
    for value in sorted(histogram):
        left -= histogram[value]
        if left <= 0:
            return value
# @@ end


# @@ watchdog
def watchdog(second, limits):
    """Called every second. Returns None or the reason for stopping."""
    if second["generator_cpu"] > limits["generator_cpu"]:
        return "INVALID: generator overloaded"          # the result would say something about us, not about them
    if second["sent"] < 0.95 * second["planned"]:
        return "INVALID: planned rate not reached"
    if second["errors"] / max(1, second["sent"]) > limits["error_rate"]:
        return "STOP: too many errors"
    if second["p99"] > limits["p99"]:
        return "STOP: too slow"
# @@ end


parts = divide(1003, 4, [f"user{i}" for i in range(10)])
assert [p["rate"] for p in parts] == [251, 251, 251, 250]
assert sorted(sum((p["users"] for p in parts), [])) == sorted(f"user{i}" for i in range(10))

# Target with known behaviour: 20 ms each, but it stands still from second 5 to 7.
sent = planned_times(0, rate=100, seconds=10)
from_plan = {}
for t in sent:
    done = max(t, 7.0) + 0.02 if 5 <= t < 7 else t + 0.02
    ms = bucket((done - t) * 1000)
    from_plan[ms] = from_plan.get(ms, 0) + 1
assert percentile(from_plan, 0.5) == 20 and percentile(from_plan, 0.99) > 1800      # users feel the pause

one_user_waits = {20: 799, 2020: 1}                     # closed model: only ONE request noticed it
assert percentile(one_user_waits, 0.99) == 20           # coordinated omission: looks perfect

a, b = {20: 990, 30: 10}, {20: 500, 900: 500}
assert percentile(merge([a, b]), 0.99) == 900
assert (percentile(a, 0.99) + percentile(b, 0.99)) / 2 == 460       # average of percentiles: wrong

limits = {"generator_cpu": 0.7, "error_rate": 0.05, "p99": 800}
fine = {"generator_cpu": 0.4, "planned": 1000, "sent": 998, "errors": 2, "p99": 120}
assert watchdog(fine, limits) is None
assert watchdog({**fine, "errors": 200}, limits) == "STOP: too many errors"
assert watchdog({**fine, "p99": 1500}, limits) == "STOP: too slow"
assert watchdog({**fine, "sent": 700}, limits).startswith("INVALID")
assert watchdog({**fine, "generator_cpu": 0.95, "p99": 1500}, limits).startswith("INVALID")
print("all checks passed")
