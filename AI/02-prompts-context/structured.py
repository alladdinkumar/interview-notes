"""Check a model's JSON before using it, and allow exactly one repair."""
import json

SEVERITIES = {"critical", "high", "medium", "low"}


# @@ validate
def problems(answer):
    """Format first, then meaning. An empty list means it may be used."""
    try:
        data = json.loads(answer)
    except ValueError as e:
        return [f"not JSON: {e.args[0].split(':')[0]}"]
    if not isinstance(data, dict):
        return ["not a JSON object"]
    found = []
    if data.get("severity") not in SEVERITIES:
        found.append(f"severity must be one of {sorted(SEVERITIES)}")
    if not isinstance(data.get("needs_info"), bool):
        found.append("needs_info must be true or false")
    elif data["needs_info"] and not data.get("missing"):          # meaning, not only shape
        found.append("needs_info is true but nothing is listed as missing")
    return found


def classify(model, prompt):
    answer = model(prompt)
    if issues := problems(answer):
        answer = model(f"{prompt}\n\nYour last answer was rejected: {'; '.join(issues)}. Answer again.")
        if issues := problems(answer):
            raise ValueError(f"unusable answer: {issues}")        # fail clearly, never guess
    return json.loads(answer)
# @@ end


if __name__ == "__main__":
    good = '{"severity": "high", "needs_info": false, "missing": []}'
    assert problems(good) == []
    assert problems("Sure! Here it is")[0].startswith("not JSON")
    assert problems("[]") == ["not a JSON object"]
    assert problems('{"severity": "urgent", "needs_info": "no"}') == [
        "severity must be one of ['critical', 'high', 'low', 'medium']", "needs_info must be true or false"]
    assert len(problems('{"severity": "low", "needs_info": true, "missing": []}')) == 1

    replies = iter(["oops", good])
    seen = []
    assert classify(lambda p: (seen.append(p), next(replies))[1], "Classify")["severity"] == "high"
    assert "rejected: not JSON" in seen[1]
    try:
        classify(lambda p: "never JSON", "Classify")
        raise AssertionError("should have failed")
    except ValueError as e:
        assert "unusable" in str(e)
