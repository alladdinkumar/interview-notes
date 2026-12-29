"""Find flaky tests in stored results, and work out what a flake rate costs."""
import math
from collections import defaultdict


# @@ detect
def flaky_tests(results):
    """results: (test, commit, passed) for every attempt. Worst first."""
    outcomes = defaultdict(lambda: defaultdict(list))
    for test, commit, passed in results:
        outcomes[test][commit].append(passed)
    report = []
    for test, commits in outcomes.items():
        mixed = [runs for runs in commits.values() if len(set(runs)) == 2]   # same code, both outcomes
        if mixed:
            attempts = [p for runs in mixed for p in runs]
            report.append((test, len(mixed), attempts.count(False) / len(attempts)))
    return sorted(report, key=lambda r: (-r[1], -r[2], r[0]))
# @@ end


def chance_all_green(tests, flake_rate):
    return (1 - flake_rate) ** tests


def runs_to_trust_a_fix(old_failure_rate, luck=0.05):
    """Green runs in a row needed before luck is a poor explanation."""
    return math.ceil(math.log(luck) / math.log(1 - old_failure_rate))


if __name__ == "__main__":
    data = [("login", "a1", True), ("login", "a1", False), ("login", "b2", True),
            ("pay", "a1", False), ("pay", "a1", False),                      # broken, not flaky
            ("cart", "a1", True), ("cart", "b2", False),                     # changed between commits, not flaky
            ("search", "a1", False), ("search", "a1", True), ("search", "b2", False), ("search", "b2", True)]
    assert flaky_tests(data) == [("search", 2, 0.5), ("login", 1, 0.5)]
    assert flaky_tests([]) == []
    assert round(chance_all_green(500, 0.001), 2) == 0.61
    assert runs_to_trust_a_fix(0.05) == 59
    assert round(0.95 ** 20, 2) == 0.36
