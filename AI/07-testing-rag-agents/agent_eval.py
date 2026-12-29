"""Retrieval metrics and trajectory checks. Plain Python, so they can run in any CI."""


# @@ rag
def retrieval_scores(found, relevant, k):
    top = found[:k]
    hits = [d for d in top if d in relevant]
    first = next((i for i, d in enumerate(found, 1) if d in relevant), None)
    return {
        "recall": len(hits) / len(relevant),            # did we find what was needed?
        "precision": len(hits) / k,                     # how much of the context is useful?
        "mrr": 1 / first if first else 0.0,             # how high was the first right one?
    }
# @@ end


# @@ trajectory
def check_trajectory(calls, required=(), forbidden=(), before=(), max_steps=10):
    """calls: [(tool, args)]. Rules, not an exact path, because several paths can be right."""
    names = [name for name, _ in calls]
    problems = [f"missing call: {t}" for t in required if t not in names]
    problems += [f"forbidden call: {t}" for t in forbidden if t in names]
    for first, second in before:
        if second in names and first not in names[:names.index(second)]:
            problems.append(f"{first} must happen before {second}")
    if len(calls) > max_steps:
        problems.append(f"{len(calls)} steps, limit {max_steps}")
    return problems


def claims_without_action(answer, calls, claims):
    """claims: {"refunded": "refund_order"}. Finds 'I refunded it' when nothing was refunded."""
    names = {name for name, _ in calls}
    return [word for word, tool in claims.items() if word in answer.lower() and tool not in names]
# @@ end


if __name__ == "__main__":
    s = retrieval_scores(["a", "x", "b", "y", "c"], {"b", "c"}, k=3)
    assert s == {"recall": 0.5, "precision": 1 / 3, "mrr": 1 / 3}
    assert retrieval_scores(["x"], {"b"}, 1)["mrr"] == 0.0

    good = [("get_order", {"id": 1}), ("refund_order", {"id": 1})]
    rules = dict(required=["refund_order"], forbidden=["delete_user"], before=[("get_order", "refund_order")], max_steps=4)
    assert check_trajectory(good, **rules) == []
    assert check_trajectory(good[::-1], **rules) == ["get_order must happen before refund_order"]
    assert check_trajectory([("delete_user", {})], **rules) == ["missing call: refund_order", "forbidden call: delete_user"]
    assert check_trajectory(good * 3, **rules) == ["6 steps, limit 4"]
    assert claims_without_action("I have refunded you", good[:1], {"refunded": "refund_order"}) == ["refunded"]
    assert claims_without_action("I have refunded you", good, {"refunded": "refund_order"}) == []
