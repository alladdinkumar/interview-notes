import random
from itertools import combinations


# @@ merge-intervals
def merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:         # touching ends count as overlapping here
            out[-1][1] = max(out[-1][1], end)   # the new one may lie inside
        else:
            out.append([start, end])
    return out


# @@ keep-most
def fewest_removals(intervals):
    kept, last_end = 0, float("-inf")
    for start, end in sorted(intervals, key=lambda i: i[1]):    # earliest end first
        if start >= last_end:
            kept += 1
            last_end = end
    return len(intervals) - kept


# @@ rooms
def rooms_needed(meetings):
    starts = sorted(s for s, _ in meetings)
    ends = sorted(e for _, e in meetings)
    rooms = freed = 0
    for s in starts:
        if s < ends[freed]:
            rooms += 1                          # nobody has left yet
        else:
            freed += 1                          # take over the room that became free
    return rooms


# @@ jumps
def fewest_jumps(a):
    jumps = end = farthest = 0
    for i in range(len(a) - 1):                 # not the last place: we are there already
        farthest = max(farthest, i + a[i])
        if i == end:                            # the current jump ends here
            jumps += 1
            end = farthest
    return jumps
# @@ end


if __name__ == "__main__":
    assert merge([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
    assert merge([[1, 9], [2, 3]]) == [[1, 9]] and merge([[4, 5], [1, 4]]) == [[1, 5]] and merge([]) == []
    assert rooms_needed([[0, 30], [5, 10], [15, 20]]) == 2 and rooms_needed([[1, 2], [2, 3]]) == 1 and rooms_needed([]) == 0
    assert fewest_jumps([2, 3, 1, 1, 4]) == 2 and fewest_jumps([0]) == 0
    random.seed(1)
    for _ in range(200):
        a = [[s, s + random.randint(1, 5)] for s in (random.randint(0, 9) for _ in range(random.randint(1, 7)))]

        def fits(group):
            return all(x[1] <= y[0] or y[1] <= x[0] for x, y in combinations(group, 2))

        most = max(k for k in range(len(a) + 1) if any(fits(g) for g in combinations(a, k)))
        assert fewest_removals(a) == len(a) - most
        assert rooms_needed(a) == max(sum(s <= t < e for s, e in a) for t in range(16))
        assert sorted({t for s, e in merge(a) for t in range(s, e)}) == sorted({t for s, e in a for t in range(s, e)})
        j = [random.randint(1, 4) for _ in range(random.randint(1, 9))]
        best = [0] + [99] * (len(j) - 1)
        for i, reach in enumerate(j):
            for k in range(i + 1, min(len(j), i + reach + 1)):
                best[k] = min(best[k], best[i] + 1)
        assert fewest_jumps(j) == best[-1]
