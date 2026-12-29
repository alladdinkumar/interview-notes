import random
from collections import Counter


# @@ max-average
def max_average(a, k):
    total = best = sum(a[:k])
    for i in range(k, len(a)):
        total += a[i] - a[i - k]                # one comes in, one falls out
        best = max(best, total)
    return best / k


# @@ longest-unique
def longest_unique(s):
    last, left, best = {}, 0, 0
    for right, c in enumerate(s):
        if last.get(c, -1) >= left:             # a repeat inside the window
            left = last[c] + 1
        last[c] = right
        best = max(best, right - left + 1)
    return best


# @@ replace-letters
def longest_after_replacing(s, k):
    count, left, highest = Counter(), 0, 0
    for right, c in enumerate(s):
        count[c] += 1
        highest = max(highest, count[c])
        if right - left + 1 - highest > k:      # too many letters to replace
            count[s[left]] -= 1
            left += 1
    return len(s) - left                        # the window never gets smaller


# @@ min-window
def min_window(s, t):
    need, missing = Counter(t), len(t)
    best, left = (len(s) + 1, 0), 0             # (length, start)
    for right, c in enumerate(s):
        missing -= need[c] > 0
        need[c] -= 1                            # below 0: more than we need
        while missing == 0:
            best = min(best, (right - left + 1, left))
            need[s[left]] += 1
            missing += need[s[left]] > 0
            left += 1
    length, start = best
    return s[start:start + length] if length <= len(s) else ""
# @@ end


if __name__ == "__main__":
    assert max_average([1, 12, -5, -6, 50, 3], 4) == 12.75 and max_average([5], 1) == 5
    assert [longest_unique(s) for s in ("abcabcbb", "bbbbb", "", "abba")] == [3, 1, 0, 2]
    assert longest_after_replacing("AABABBA", 1) == 4 and longest_after_replacing("", 2) == 0
    assert min_window("ADOBECODEBANC", "ABC") == "BANC" and min_window("a", "aa") == ""
    random.seed(1)
    for _ in range(300):
        s = "".join(random.choices("abc", k=random.randint(1, 9)))
        t = "".join(random.choices("abc", k=random.randint(1, 3)))
        parts = [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
        assert longest_unique(s) == max(len(p) for p in parts if len(set(p)) == len(p))
        assert longest_after_replacing(s, 1) == max(len(p) for p in parts if len(p) - max(Counter(p).values()) <= 1)
        fits = [len(p) for p in parts if not Counter(t) - Counter(p)]
        assert len(min_window(s, t)) == min(fits, default=0)
