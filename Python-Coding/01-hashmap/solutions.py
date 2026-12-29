from collections import Counter, defaultdict


# @@ two-sum
def two_sum(nums, target):
    seen = {}                                   # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i                             # after the check: never pair x with itself
    return []


# @@ group-anagrams
def group_anagrams(words):
    groups = defaultdict(list)
    for w in words:
        groups["".join(sorted(w))].append(w)    # same letters, same key
    return list(groups.values())


# @@ longest-consecutive
def longest_consecutive(nums):
    numbers, best = set(nums), 0
    for x in numbers:                           # the set, so duplicates cost nothing
        if x - 1 in numbers:
            continue                            # not the start of a run
        end = x
        while end + 1 in numbers:
            end += 1
        best = max(best, end - x + 1)
    return best


# @@ first-unique
def first_unique(s):
    count = Counter(s)
    return next((i for i, c in enumerate(s) if count[c] == 1), -1)
# @@ end


if __name__ == "__main__":
    assert two_sum([2, 7, 11, 15], 9) == [0, 1] and two_sum([3, 3], 6) == [0, 1] and two_sum([3], 6) == []
    assert group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"]) == [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
    assert longest_consecutive([100, 4, 200, 1, 3, 2, 2]) == 4 and longest_consecutive([]) == 0
    assert first_unique("leetcode") == 0 and first_unique("aabb") == -1
