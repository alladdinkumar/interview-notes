# @@ series
def differences(times):
    """Delta of delta: regular times become zeros, and zeros need one bit."""
    first = [b - a for a, b in zip(times, times[1:])]
    return first[:1] + [b - a for a, b in zip(first, first[1:])]


def rate(points):
    """Increase per second of a counter. A smaller value means: the process was restarted."""
    increase = 0
    for (_, a), (_, b) in zip(points, points[1:]):
        increase += b - a if b >= a else b
    return increase / (points[-1][0] - points[0][0])


def downsample(points, seconds):
    result = {}
    for t, v in points:
        low, high, total, n = result.get(t // seconds * seconds, (v, v, 0, 0))
        result[t // seconds * seconds] = (min(low, v), max(high, v), total + v, n + 1)
    return result
# @@ end


# @@ histogram
BUCKETS = [5, 10, 25, 50, 100, 250, 500, 1000, 2500]            # upper limits in ms


def histogram(values):
    return [sum(low < v <= high for v in values) for low, high in zip([0] + BUCKETS, BUCKETS)]


def percentile(counts, p):
    target, seen = p * sum(counts), 0
    for low, high, n in zip([0] + BUCKETS, BUCKETS, counts):
        if n and seen + n >= target:
            return low + (high - low) * (target - seen) / n     # assumed even within the bucket
        seen += n
# @@ end


# @@ alert
def alerts(values, limit, hold):
    """Report only if the limit is exceeded `hold` times in a row. One message per incident."""
    row, active, messages = 0, False, []
    for minute, value in enumerate(values):
        row = row + 1 if value > limit else 0
        if row >= hold and not active:
            active = True
            messages.append((minute, "firing"))
        elif row == 0 and active:
            active = False
            messages.append((minute, "resolved"))
    return messages
# @@ end


assert differences([100, 110, 120, 130, 141]) == [10, 0, 0, 1]
assert rate([(0, 100), (10, 200), (20, 50), (30, 150)]) == 250 / 30         # restart after 10 s
peak = downsample([(0, 1), (10, 1), (20, 97), (30, 1)], 60)[0]
assert peak == (1, 97, 100, 4)                                              # the average alone (25) hides the 97

quiet, busy = [8] * 990 + [40] * 10, [90] * 50 + [900] * 50
together = [a + b for a, b in zip(histogram(quiet), histogram(busy))]
exact = sorted(quiet + busy)[int(0.99 * 1100) - 1]
assert exact == 900 and 500 < percentile(together, 0.99) <= 1000            # right bucket
average = (percentile(histogram(quiet), 0.99) + percentile(histogram(busy), 0.99)) / 2
assert average < 510                                                        # average of two p99: far too low

assert alerts([1, 9, 1, 9, 9, 9, 9, 2, 1], limit=5, hold=3) == [(5, "firing"), (7, "resolved")]
print("all checks passed")
