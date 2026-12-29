import random
from functools import cache
from itertools import combinations


# @@ robber
def rob(houses):
    before, best = 0, 0                         # best up to two back, best so far
    for money in houses:
        before, best = best, max(best, before + money)
    return best


# @@ coins
def coin_change(coins, amount):
    best = [0] + [amount + 1] * amount          # amount + 1 means: not possible
    for s in range(1, amount + 1):
        for coin in coins:
            if coin <= s:
                best[s] = min(best[s], best[s - coin] + 1)
    return best[amount] if best[amount] <= amount else -1


# @@ partition
def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    reachable = 1                               # bit s is set: sum s can be reached
    for x in nums:
        reachable |= reachable << x             # with and without x
    return bool(reachable >> (total // 2) & 1)


# @@ max-subarray
def max_subarray(a):
    best = here = a[0]                          # not 0: all may be negative
    for x in a[1:]:
        here = max(x, here + x)                 # start new, or extend
        best = max(best, here)
    return best


# @@ unique-paths
def unique_paths(rows, cols):
    row = [1] * cols                            # one way along the top edge
    for _ in range(rows - 1):
        for c in range(1, cols):
            row[c] += row[c - 1]                # from above + from the left
    return row[-1]
# @@ end


if __name__ == "__main__":
    @cache
    def rob_slow(houses):
        return 0 if not houses else max(rob_slow(houses[1:]), houses[0] + rob_slow(houses[2:]))

    @cache
    def coins_slow(coins, amount):
        if amount <= 0:
            return 0 if amount == 0 else float("inf")
        return 1 + min((coins_slow(coins, amount - c) for c in coins), default=float("inf"))

    random.seed(1)
    for _ in range(300):                        # the slow, obvious versions are the oracle
        a = [random.randint(1, 9) for _ in range(random.randint(1, 7))]
        assert rob(a) == rob_slow(tuple(a))
        coins, amount = tuple(set(a)), random.randint(0, 25)
        slow = coins_slow(coins, amount)
        assert coin_change(coins, amount) == (-1 if slow == float("inf") else slow)
        assert can_partition(a) == any(2 * sum(c) == sum(a) for k in range(len(a) + 1) for c in combinations(a, k))
        z = [x - 5 for x in a]
        assert max_subarray(z) == max(sum(z[i:j]) for i in range(len(z)) for j in range(i + 1, len(z) + 1))
    assert coin_change([1, 3, 4], 6) == 2 and coin_change([2], 3) == -1 and rob([]) == 0
    assert unique_paths(3, 7) == 28 and unique_paths(1, 1) == 1
