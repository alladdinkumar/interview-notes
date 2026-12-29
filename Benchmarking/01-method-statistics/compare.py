import random
from statistics import mean, median, stdev


# @@ compare
def cv(times):
    return stdev(times) / mean(times) * 100             # spread in per cent


def difference(a, b, rounds=4000, seed=1):
    """How much slower is b than a, in per cent, with a 95 % interval (bootstrap)."""
    rng, changes = random.Random(seed), []
    for _ in range(rounds):                             # draw new samples from the measured ones
        x, y = median(rng.choices(a, k=len(a))), median(rng.choices(b, k=len(b)))
        changes.append((y / x - 1) * 100)
    changes.sort()
    return (median(b) / median(a) - 1) * 100, changes[int(rounds * 0.025)], changes[int(rounds * 0.975)]


def verdict(a, b, matters=3):
    change, low, high = difference(a, b)
    if low > 0 and change >= matters:
        return "slower"
    if high < 0 and change <= -matters:
        return "faster"
    return "no proven difference" if high - low < 2 * matters else "too noisy, measure more"
# @@ end


rng = random.Random(7)


def measured(ms, noise, n=15):                          # like real times: rarely faster, sometimes much slower
    return [ms * (1 + abs(rng.gauss(0, noise)) + (0.3 if rng.random() < 0.05 else 0)) for _ in range(n)]


# @@ use
quiet_a, quiet_a2, quiet_b = measured(100, 0.01), measured(100, 0.01), measured(108, 0.01)
assert verdict(quiet_a, quiet_a2) == "no proven difference"     # A/A test: must find nothing
assert verdict(quiet_a, quiet_b) == "slower"                    # 8 per cent, clearly seen

noisy_a, noisy_b = measured(100, 0.25), measured(104, 0.25)
assert verdict(noisy_a, noisy_b) == "too noisy, measure more"   # 4 per cent cannot be seen here
# @@ end

false_alarms = sum(verdict(measured(100, 0.02), measured(100, 0.02)) in ("slower", "faster") for _ in range(40))
print(f"spread quiet {cv(quiet_a):.1f} %, noisy {cv(noisy_a):.1f} %; false alarms in 40 A/A tests: {false_alarms}")
assert false_alarms <= 2
