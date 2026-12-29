import random
from bisect import bisect_left
from functools import cache
from itertools import combinations


# @@ lcs
def longest_common_subsequence(a, b):
    row = [0] * (len(b) + 1)
    for x in a:
        diagonal = 0                            # the cell above and to the left
        for j, y in enumerate(b, 1):
            above = row[j]
            row[j] = diagonal + 1 if x == y else max(above, row[j - 1])
            diagonal = above
    return row[-1]


# @@ edit-distance
def edit_distance(a, b):
    row = list(range(len(b) + 1))               # from the empty text: only inserts
    for i, x in enumerate(a, 1):
        diagonal, row[0] = row[0], i            # to the empty text: only deletes
        for j, y in enumerate(b, 1):
            above = row[j]
            row[j] = diagonal if x == y else 1 + min(diagonal, above, row[j - 1])
            diagonal = above
    return row[-1]


# @@ lis
def longest_increasing(a):
    tails = []                                  # tails[k]: smallest end of length k + 1
    for x in a:
        i = bisect_left(tails, x)
        tails[i:i + 1] = [x]                    # replaces one value, or appends at the end
    return len(tails)


# @@ palindrome
def longest_palindrome(s):
    best = ""
    for center in range(len(s)):
        for left, right in ((center, center), (center, center + 1)):    # odd, even
            while left >= 0 and right < len(s) and s[left] == s[right]:
                left, right = left - 1, right + 1
            if right - left - 1 > len(best):
                best = s[left + 1:right]
    return best
# @@ end


if __name__ == "__main__":
    @cache
    def slow_edit(a, b):
        if not a or not b:
            return len(a) + len(b)
        if a[0] == b[0]:
            return slow_edit(a[1:], b[1:])
        return 1 + min(slow_edit(a[1:], b[1:]), slow_edit(a[1:], b), slow_edit(a, b[1:]))

    def parts(s):
        return {tuple(c) for k in range(len(s) + 1) for c in combinations(s, k)}

    random.seed(1)
    for _ in range(200):
        a, b = ("".join(random.choices("abc", k=random.randint(0, 7))) for _ in range(2))
        assert longest_common_subsequence(a, b) == max(map(len, parts(a) & parts(b)))
        assert edit_distance(a, b) == slow_edit(a, b)
        nums = [random.randint(0, 6) for _ in range(random.randint(0, 8))]
        assert longest_increasing(nums) == max(len(p) for p in parts(nums) if all(x < y for x, y in zip(p, p[1:])))
        best = longest_palindrome(a)
        assert best == best[::-1] and best in a
        assert len(best) == max((j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if a[i:j] == a[i:j][::-1]), default=0)
    assert longest_common_subsequence("abcde", "ace") == 3 and edit_distance("horse", "ros") == 3
