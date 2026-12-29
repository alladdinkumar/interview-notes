import copy

# @@ copies
original = {"user": "asha", "roles": ["qa"]}
shallow = original.copy()               # also: dict(original), original | {}
deep = copy.deepcopy(original)

original["roles"].append("lead")
assert shallow["roles"] == ["qa", "lead"]       # the inner list is shared
assert deep["roles"] == ["qa"]                  # independent
# @@ end

# @@ syntax
first, *middle, last = [1, 2, 3, 4]                         # unpacking
squares = {n: n * n for n in range(5) if n % 2}             # comprehension with a condition
settings = {"retries": 1, "url": "local"} | {"retries": 3}  # merge, the right one wins
label = f"{1234567.891:,.2f} {0.256:.1%} {'ok':>5}"         # format

match {"type": "error", "code": 503}:                       # structural pattern matching
    case {"type": "error", "code": code} if code >= 500:
        kind = f"server error {code}"
    case {"type": "error"}:
        kind = "client error"
    case _:
        kind = "fine"
# @@ end

assert (first, middle, last) == (1, [2, 3], 4) and squares == {1: 1, 3: 9}
assert settings == {"retries": 3, "url": "local"} and kind == "server error 503"
assert label == "1,234,567.89 25.6%    ok"

a = [1, 2]
b = a
b.append(3)
b = b + [4]
assert a == [1, 2, 3] and b == [1, 2, 3, 4]
t = ([],)
t[0].append(1)
assert t == ([1],)
try:
    hash(t)
    raise SystemExit("must not be hashable")
except TypeError:
    pass
assert list(dict.fromkeys([3, 1, 3, 2, 1])) == [3, 1, 2]
assert 0.1 + 0.2 != 0.3 and isinstance(True, int)
