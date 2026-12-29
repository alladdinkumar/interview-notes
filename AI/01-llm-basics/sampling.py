"""How temperature and top-p change the choice of the next token."""
import math
import random


# @@ softmax
def probabilities(scores, temperature=1.0):
    """Softmax: turn scores into probabilities. Low temperature favours the best even more."""
    top = max(scores)
    weights = [math.exp((s - top) / temperature) for s in scores]
    return [w / sum(weights) for w in weights]


def top_p(probs, p):
    """Keep the most likely tokens until they cover p, then share the rest of the probability."""
    kept, total = {}, 0.0
    for i in sorted(range(len(probs)), key=lambda i: -probs[i]):
        kept[i] = probs[i]
        total += probs[i]
        if total >= p:
            break
    return {i: v / total for i, v in kept.items()}
# @@ end


if __name__ == "__main__":
    def percent(t):
        return [round(100 * p, 1) for p in probabilities([2.0, 1.0, 0.1], t)]

    assert percent(0.2) == [99.3, 0.7, 0.0]
    assert percent(1.0) == [65.9, 24.2, 9.9]
    assert percent(2.0) == [50.2, 30.4, 19.4]
    assert list(top_p(probabilities([2.0, 1.0, 0.1]), 0.9)) == [0, 1]
    random.seed(1)
    picks = random.choices("ABC", probabilities([2.0, 1.0, 0.1]), k=10_000)
    assert 0.64 < picks.count("A") / 10_000 < 0.68
