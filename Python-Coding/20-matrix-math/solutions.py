import math
import random


# @@ spiral
def spiral(m):
    out = []
    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
    while top <= bottom and left <= right:
        out += m[top][left:right + 1]
        out += [m[r][right] for r in range(top + 1, bottom + 1)]
        if top < bottom and left < right:       # not for a single row or column
            out += [m[bottom][c] for c in range(right - 1, left - 1, -1)]
            out += [m[r][left] for r in range(bottom - 1, top, -1)]
        top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
    return out


# @@ rotate
def rotate(m):
    n = len(m)
    for r in range(n):
        for c in range(r):                      # only below the diagonal, or it turns back
            m[r][c], m[c][r] = m[c][r], m[r][c]
    for row in m:
        row.reverse()


# @@ zeroes
def set_zeroes(m):
    first_col = any(row[0] == 0 for row in m)
    for r, row in enumerate(m):
        for c in range(1, len(row)):
            if row[c] == 0:
                m[0][c] = row[0] = 0            # marks in the first row and column
    for r in reversed(range(len(m))):           # the marks in row 0 are used last
        for c in range(1, len(m[0])):
            if m[r][0] == 0 or m[0][c] == 0:
                m[r][c] = 0
        if first_col:
            m[r][0] = 0


# @@ power
def power(x, n):
    if n < 0:
        x, n = 1 / x, -n
    result = 1
    while n:
        if n & 1:
            result *= x
        x *= x                                  # x, x^2, x^4, x^8 ...
        n >>= 1
    return result


# @@ primes
def count_primes(n):
    """How many primes are smaller than n?"""
    prime = bytearray([1]) * n
    prime[:2] = bytes(min(n, 2))                # 0 and 1 are not prime
    for p in range(2, math.isqrt(n) + 1):
        if p < n and prime[p]:
            prime[p * p::p] = bytes(len(range(p * p, n, p)))
    return sum(prime)


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a
# @@ end


if __name__ == "__main__":
    assert spiral([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]
    assert spiral([[1, 2, 3]]) == [1, 2, 3] and spiral([[1], [2]]) == [1, 2] and spiral([[1, 2, 3, 4], [5, 6, 7, 8]]) == [1, 2, 3, 4, 8, 7, 6, 5]
    random.seed(1)
    for _ in range(200):
        rows, cols = random.randint(1, 5), random.randint(1, 5)
        m = [[random.randint(0, 6) for _ in range(cols)] for _ in range(rows)]
        assert sorted(spiral(m)) == sorted(x for row in m for x in row)
        want = [[0 if 0 in m[r] or any(row[c] == 0 for row in m) else m[r][c] for c in range(cols)] for r in range(rows)]
        set_zeroes(m)
        assert m == want
        q = [[random.randint(0, 9) for _ in range(rows)] for _ in range(rows)]
        turned = [list(r) for r in zip(*q[::-1])]
        rotate(q)
        assert q == turned
        a, b, n = random.randint(0, 99), random.randint(0, 99), random.randint(-9, 9)
        assert gcd(a, b) == math.gcd(a, b) and math.isclose(power(1.5, n), 1.5 ** n)
    assert [count_primes(n) for n in (0, 1, 2, 3, 10, 26, 100, 1000)] == [0, 0, 0, 1, 4, 9, 25, 168]
