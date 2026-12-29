from itertools import combinations, permutations as all_orders


# @@ subsets
def subsets(nums):
    out, path = [], []

    def go(start):
        out.append(path[:])                     # a copy, not the list itself
        for i in range(start, len(nums)):
            path.append(nums[i])                # choose
            go(i + 1)                           # explore
            path.pop()                          # undo

    go(0)
    return out


# @@ permutations
def permutations(nums):
    out = []

    def go(first):
        if first == len(nums):
            out.append(nums[:])
        for i in range(first, len(nums)):
            nums[first], nums[i] = nums[i], nums[first]
            go(first + 1)
            nums[first], nums[i] = nums[i], nums[first]

    go(0)
    return out


# @@ combination-sum
def combination_sum(candidates, target):
    candidates, out, path = sorted(candidates), [], []

    def go(start, rest):
        if rest == 0:
            out.append(path[:])
            return
        for i in range(start, len(candidates)):
            if candidates[i] > rest:
                break                           # sorted: all others are too large as well
            path.append(candidates[i])
            go(i, rest - candidates[i])         # i again: it may be used once more
            path.pop()

    go(0, target)
    return out


# @@ word-search
def exist(board, word):
    def go(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < len(board) and 0 <= c < len(board[0])) or board[r][c] != word[i]:
            return False
        board[r][c] = None                      # on the path now
        found = go(r + 1, c, i + 1) or go(r - 1, c, i + 1) or go(r, c + 1, i + 1) or go(r, c - 1, i + 1)
        board[r][c] = word[i]                   # undo, also after success
        return found

    return any(go(r, c, 0) for r in range(len(board)) for c in range(len(board[0])))


# @@ queens
def n_queens(n):
    out, cols = [], []                          # cols[r] is the column of the queen in row r
    used, falling, rising = set(), set(), set()

    def go(r):
        if r == n:
            out.append(cols[:])
            return
        for c in range(n):
            if c in used or r - c in falling or r + c in rising:
                continue
            used.add(c); falling.add(r - c); rising.add(r + c); cols.append(c)
            go(r + 1)
            used.remove(c); falling.remove(r - c); rising.remove(r + c); cols.pop()

    go(0)
    return out
# @@ end


if __name__ == "__main__":
    for n in range(6):
        a = list(range(n))
        assert sorted(map(tuple, subsets(a))) == sorted(c for k in range(n + 1) for c in combinations(a, k))
        assert sorted(map(tuple, permutations(a))) == sorted(all_orders(a)) and a == list(range(n))
    assert combination_sum([2, 3, 6, 7], 7) == [[2, 2, 3], [7]] and combination_sum([2], 1) == []
    board = [list("ABCE"), list("SFCS"), list("ADEE")]
    assert exist(board, "ABCCED") and exist(board, "SEE") and not exist(board, "ABCB") and board[0] == list("ABCE")
    assert [len(n_queens(n)) for n in (1, 2, 3, 4, 5, 6, 8)] == [1, 0, 0, 2, 10, 4, 92]
