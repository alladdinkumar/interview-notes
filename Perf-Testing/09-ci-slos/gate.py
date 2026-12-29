"""A performance gate that compares medians and respects noise."""
import statistics


# @@ gate
def gate(baseline_runs, new_runs, allowed=0.10, max_noise=0.20):
    """Each list holds the p95 of repeated runs. Returns (verdict, change)."""
    if min(len(baseline_runs), len(new_runs)) < 3:
        return "need at least 3 runs", None

    def noise(runs):                      # typical distance from the median, as a share of it
        middle = statistics.median(runs)
        return statistics.median(abs(r - middle) for r in runs) / middle

    before, after = statistics.median(baseline_runs), statistics.median(new_runs)
    change = after / before - 1
    spread = max(noise(baseline_runs), noise(new_runs))
    if spread > max_noise:
        return "too noisy, no decision", change
    limit = max(allowed, 3 * spread)
    return ("FAIL" if change > limit else "pass"), change
# @@ end


def error_budget_minutes(slo, days=30):
    return (1 - slo) * days * 24 * 60


def budget_used(burn_rate, hours, days=30):
    return burn_rate * hours / (days * 24)


if __name__ == "__main__":
    base = [200, 204, 198, 201, 260]                                  # one bad run does not matter
    assert gate(base, [203, 206, 199]) == ("pass", 203 / 201 - 1)
    assert gate(base, [250, 252, 247])[0] == "FAIL"
    assert gate(base, [100, 250, 400])[0] == "too noisy, no decision"
    assert gate([200], [300])[0] == "need at least 3 runs"
    assert round(error_budget_minutes(0.999), 1) == 43.2
    assert round(budget_used(14.4, 1), 3) == 0.02
    assert round(1.05 ** 5 - 1, 2) == 0.28
