import heapq


# @@ shards
def shards(durations, runners):
    """Longest first, always to the runner with the least work."""
    heap = [(0, i, []) for i in range(runners)]
    for test, seconds in sorted(durations.items(), key=lambda x: (-x[1], x[0])):
        load, i, tests = heapq.heappop(heap)
        heapq.heappush(heap, (load + seconds, i, tests + [test]))
    return sorted(heap, key=lambda x: x[1])
# @@ end


# @@ select
def select(changed, uses, tests_of, always):
    """All tests of the changed modules and of everything that uses them."""
    affected, todo = set(), list(changed)
    while todo:
        module = todo.pop()
        if module not in affected:
            affected.add(module)
            todo += [m for m, needs in uses.items() if module in needs]
    return set(always) | {t for m in affected for t in tests_of.get(m, ())}
# @@ end


# @@ flaky
def unstable(history, limit=0.02):
    """history: (test, commit, passed). Both results for the SAME commit = unstable."""
    seen = {}
    for test, commit, passed in history:
        seen.setdefault(test, {}).setdefault(commit, set()).add(passed)
    rates = {t: sum(len(r) == 2 for r in commits.values()) / len(commits) for t, commits in seen.items()}
    return {t: rate for t, rate in rates.items() if rate > limit}
# @@ end


durations = {"checkout": 300, "search": 60, "login": 60, "cart": 60, "profile": 60, "help": 60}
plan = shards(durations, 2)
assert sorted(load for load, _, _ in plan) == [300, 300]        # by number it would be 420 and 180
assert sorted(t for _, _, tests in plan for t in tests) == sorted(durations)

uses = {"checkout": {"cart", "payment"}, "cart": {"price"}, "search": {"catalogue"}}
tests_of = {"price": ["t_price"], "cart": ["t_cart"], "checkout": ["t_checkout"], "search": ["t_search"]}
assert select(["price"], uses, tests_of, always=["t_smoke"]) == {"t_smoke", "t_price", "t_cart", "t_checkout"}
assert select(["search"], uses, tests_of, always=["t_smoke"]) == {"t_smoke", "t_search"}

history = [("t_cart", f"c{i}", True) for i in range(20)] + [("t_cart", "c3", False)]        # both for c3
history += [("t_price", f"c{i}", i < 10) for i in range(20)]        # broken since c10: real, not unstable
assert unstable(history) == {"t_cart": 0.05}
print("all checks passed")
