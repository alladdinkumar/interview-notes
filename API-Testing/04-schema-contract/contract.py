"""Two small tools: find breaking changes between two schemas, and verify what a consumer needs."""

TYPES = {"string": str, "integer": int, "boolean": bool, "array": list, "object": dict}


# @@ compare
def breaking_changes(old, new, direction):
    """Schemas as {"field": {"type": ..., "required": bool, "enum": [...]}}. direction: request or response."""
    found = []
    for name, was in old.items():
        now = new.get(name)
        if now is None:
            if direction == "response":                      # somebody may read it
                found.append(f"{name}: removed")
            continue
        if now["type"] != was["type"]:
            found.append(f"{name}: {was['type']} became {now['type']}")
        before, after = set(was.get("enum", [])), set(now.get("enum", []))
        if direction == "request" and before - after:        # a value that used to be accepted
            found.append(f"{name}: no longer accepts {sorted(before - after)}")
        if direction == "response" and after - before:       # a value the reader does not know
            found.append(f"{name}: may now return {sorted(after - before)}")
    if direction == "request":
        for name, now in new.items():
            if now.get("required") and not old.get(name, {}).get("required"):
                found.append(f"{name}: is now required")
    return found


def verify(expected, answer):
    """Consumer contract: only the fields that this consumer uses, compared by type and not by value."""
    problems = []
    for name, kind in expected.items():
        if name not in answer:
            problems.append(f"{name}: missing")
        elif type(answer[name]) is not TYPES[kind]:          # type(), because True is also an int
            problems.append(f"{name}: expected {kind}, got {type(answer[name]).__name__}")
    return problems
# @@ end


if __name__ == "__main__":
    v1 = {"id": {"type": "string", "required": True}, "total": {"type": "integer"}, "status": {"type": "string", "enum": ["open", "paid"]}}
    v2 = {"id": {"type": "integer", "required": True}, "status": {"type": "string", "enum": ["open", "paid", "held"]}, "note": {"type": "string"}}
    assert breaking_changes(v1, v2, "response") == ["id: string became integer", "total: removed", "status: may now return ['held']"]
    r1 = {"sku": {"type": "string", "required": True}, "speed": {"type": "string", "enum": ["fast", "slow"]}}
    r2 = {"sku": {"type": "string", "required": True}, "speed": {"type": "string", "enum": ["slow"]}, "country": {"type": "string", "required": True}, "gift": {"type": "boolean"}}
    assert breaking_changes(r1, r2, "request") == ["speed: no longer accepts ['fast']", "country: is now required"]
    assert breaking_changes(v1, v1 | {"extra": {"type": "string"}}, "response") == []

    needs = {"id": "string", "total": "integer"}
    assert verify(needs, {"id": "17", "total": 900, "unused": None}) == []
    assert verify(needs, {"id": "17", "total": "900"}) == ["total: expected integer, got str"]
    assert verify(needs, {"total": True}) == ["id: missing", "total: expected integer, got bool"]
