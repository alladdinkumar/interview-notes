import random
from statistics import median


# @@ gate
def gate(old, new, limit=10):
    """old and new: times from the same job, measured alternately."""
    change = (median(new) / median(old) - 1) * 100
    pairs = [(o, n) for o in old for n in new]
    slower = sum(n > o for o, n in pairs) / len(pairs)      # how often is new slower than old? 0.5 = equal
    if change > limit and slower > 0.9:
        return 1, f"FAILED: {change:.0f} % slower"          # exit code for the pipeline
    if change > limit:
        return 0, f"warning: {change:.0f} % slower, but the runs overlap. Measure again"
    return 0, f"ok ({change:+.0f} %)"
# @@ end


# @@ change
def change_point(values, smallest=5, limit=3):
    """Position of the clearest permanent step, or None. Ignores single outliers."""
    best, position = 0, None
    for i in range(smallest, len(values) - smallest + 1):
        before, after = values[:i], values[i:]
        a, b = median(before), median(after)
        noise = median([abs(v - a) for v in before] + [abs(v - b) for v in after]) or 1e-9
        score = abs(b - a) / noise * min(i, len(values) - i, 10) ** 0.5
        if score > best:
            best, position = score, i
    return position if position and abs(median(values[position:]) / median(values[:position]) - 1) * 100 > limit else None
# @@ end


assert gate([100, 101, 99, 102, 100], [118, 121, 119, 120, 125])[0] == 1
assert gate([100, 101, 99, 102, 100], [103, 101, 104, 100, 102]) == (0, "ok (+2 %)")
code, text = gate([100, 160, 90, 150, 100], [115, 85, 170, 120, 95])
assert code == 0 and text.startswith("warning")

rng = random.Random(3)
steady = [rng.gauss(200, 2) for _ in range(40)]
steady[12] = 320                                            # one outlier is no change
assert change_point(steady) is None
stepped = steady[:25] + [v * 1.06 for v in steady[25:]]     # 6 per cent slower from night 25 on
assert abs(change_point(stepped) - 25) <= 1
print("step found at night", change_point(stepped))
