"""Classification metrics from the four counts, and the trap of accuracy."""


# @@ metrics
def scores(tp, fp, fn, tn):
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": (tp + tn) / (tp + fp + fn + tn), "precision": precision, "recall": recall, "f1": f1}


def cheapest_threshold(scored, cost_miss, cost_alarm):
    """scored: [(model score, really positive)]. The business costs choose the threshold, not 0.5."""
    def cost(t):
        misses = sum(1 for s, y in scored if y and s < t)
        alarms = sum(1 for s, y in scored if not y and s >= t)
        return misses * cost_miss + alarms * cost_alarm
    return min(sorted({s for s, _ in scored}), key=cost)
# @@ end


if __name__ == "__main__":
    s = scores(tp=40, fp=60, fn=10, tn=890)
    assert (s["accuracy"], s["precision"], s["recall"], round(s["f1"], 2)) == (0.93, 0.4, 0.8, 0.53)
    lazy = scores(tp=0, fp=0, fn=50, tn=950)
    assert lazy["accuracy"] == 0.95 and lazy["recall"] == 0
    data = [(0.9, True), (0.8, False), (0.6, True), (0.4, False), (0.3, True), (0.1, False)]
    assert cheapest_threshold(data, cost_miss=10, cost_alarm=1) == 0.3
    assert cheapest_threshold(data, cost_miss=1, cost_alarm=10) == 0.9
