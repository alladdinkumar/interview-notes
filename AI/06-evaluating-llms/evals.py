"""Small, tested building blocks for evaluating model output."""
import math


# @@ confidence
def wilson(passed, total, z=1.96):
    """95% range for the true pass rate. Works for small sets and for rates near 0 or 1."""
    p = passed / total
    centre = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return centre - half, centre + half


def gate(results, baseline, critical=()):
    """results: {case id: [True, False, ...] for each repeat}. Returns the reasons to stop, if any."""
    reasons = [f"critical case failed: {c}" for c in critical if not all(results[c])]
    passed = sum(sum(runs) / len(runs) for runs in results.values())
    low, high = wilson(passed, len(results))     # count cases: repeats of one case are not new evidence
    if high < baseline:                          # worse than the baseline beyond the noise
        reasons.append(f"pass rate {passed / len(results):.0%} is below the baseline {baseline:.0%}")
    return reasons
# @@ end


# @@ kappa
def cohens_kappa(human, judge):
    """Agreement beyond chance, for two lists of verdicts about the same answers."""
    n = len(human)
    observed = sum(h == j for h, j in zip(human, judge)) / n
    chance = sum((human.count(v) / n) * (judge.count(v) / n) for v in set(human) | set(judge))
    return 1.0 if chance == 1 else (observed - chance) / (1 - chance)
# @@ end


if __name__ == "__main__":
    def shown(passed, total):
        return tuple(round(100 * x) for x in wilson(passed, total))

    assert shown(45, 50) == (79, 96), shown(45, 50)
    assert shown(180, 200) == (85, 93), shown(180, 200)
    assert shown(900, 1000) == (88, 92), shown(900, 1000)

    ok = {f"c{i}": [True] * 3 for i in range(19)} | {"c19": [True, False, True]}
    assert gate(ok, baseline=0.95) == []
    assert gate(ok, baseline=0.95, critical=["c19"]) == ["critical case failed: c19"]
    bad = {f"c{i}": [i % 2 == 0] * 3 for i in range(20)}
    assert gate(bad, baseline=0.9) == ["pass rate 50% is below the baseline 90%"]

    # 90% agreement, but the judge passes everything: worthless, and kappa shows it.
    human, judge = [True] * 9 + [False], [True] * 10
    assert sum(h == j for h, j in zip(human, judge)) == 9 and cohens_kappa(human, judge) == 0
    assert cohens_kappa([True, False] * 5, [True, False] * 5) == 1
