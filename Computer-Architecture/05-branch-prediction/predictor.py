import random


# @@ predictors
def one_bit(branches):
    """Guesses what happened last time."""
    guess, wrong = False, 0
    for taken in branches:
        wrong += guess != taken
        guess = taken
    return wrong / len(branches)


def two_bit(branches):
    """0, 1: guess no. 2, 3: guess yes. One exception does not change the opinion."""
    state, wrong = 1, 0
    for taken in branches:
        wrong += (state >= 2) != taken
        state = min(3, state + 1) if taken else max(0, state - 1)
    return wrong / len(branches)


def with_history(branches, bits=4):
    """A 2-bit counter for each pattern of the last `bits` results."""
    counters, history, wrong = {}, 0, 0
    for taken in branches:
        state = counters.get(history, 1)
        wrong += (state >= 2) != taken
        counters[history] = min(3, state + 1) if taken else max(0, state - 1)
        history = ((history << 1) | taken) & ((1 << bits) - 1)
    return wrong / len(branches)
# @@ end


# @@ patterns
loop = ([True] * 9 + [False]) * 1000                        # a loop with 10 rounds
assert round(one_bit(loop), 2) == 0.2 and round(two_bit(loop), 2) == 0.1

alternating = [True, False] * 5000                          # yes, no, yes, no
assert two_bit(alternating) >= 0.5 and with_history(alternating) < 0.001

rng = random.Random(1)
values = [rng.randrange(256) for _ in range(10_000)]
unsorted_data, sorted_data = [v >= 128 for v in values], [v >= 128 for v in sorted(values)]
assert 0.45 < with_history(unsorted_data) < 0.55            # random: no predictor can help
assert with_history(sorted_data) < 0.001                    # sorted: a handful of misses
# @@ end
print("all checks passed")
