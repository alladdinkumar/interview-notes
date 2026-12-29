from collections import deque

STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


# @@ islands
def count_islands(grid):
    land = {(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == "1"}
    islands = 0
    while land:
        islands += 1
        stack = [land.pop()]
        while stack:                            # remove the whole island
            r, c = stack.pop()
            for dr, dc in STEPS:
                cell = (r + dr, c + dc)
                if cell in land:
                    land.remove(cell)           # mark when adding
                    stack.append(cell)
    return islands


# @@ rotting
def minutes_to_rot(grid):
    fresh = {(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == 1}
    ring = [(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == 2]
    minutes = 0
    while fresh and ring:
        minutes += 1
        following = []
        for r, c in ring:
            for dr, dc in STEPS:
                cell = (r + dr, c + dc)
                if cell in fresh:
                    fresh.remove(cell)
                    following.append(cell)
        ring = following
    return -1 if fresh else minutes


# @@ clone
class Node:
    def __init__(self, value):
        self.value, self.neighbors = value, []


def clone(start):
    if not start:
        return None
    copy = {start: Node(start.value)}           # also the visited set
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for n in node.neighbors:
            if n not in copy:
                copy[n] = Node(n.value)
                queue.append(n)
            copy[node].neighbors.append(copy[n])
    return copy[start]


# @@ word-ladder
def ladder_length(begin, end, words):
    unused = set(words)
    if end not in unused:
        return 0
    queue = deque([(begin, 1)])
    while queue:
        word, length = queue.popleft()
        if word == end:
            return length
        for i in range(len(word)):
            for letter in "abcdefghijklmnopqrstuvwxyz":
                other = word[:i] + letter + word[i + 1:]
                if other in unused:
                    unused.remove(other)        # visited
                    queue.append((other, length + 1))
    return 0
# @@ end


if __name__ == "__main__":
    assert count_islands(["11000", "11000", "00100", "00011"]) == 3 and count_islands([]) == 0
    assert count_islands(["1" * 300] * 300) == 1                       # deep, without recursion
    assert minutes_to_rot([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
    assert minutes_to_rot([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1 and minutes_to_rot([[0, 2]]) == 0
    a, b, c = Node(1), Node(2), Node(3)
    a.neighbors, b.neighbors, c.neighbors = [b, c], [a, c], [a, b]
    x = clone(a)
    assert x is not a and [n.value for n in x.neighbors] == [2, 3] and x.neighbors[0].neighbors[0] is x and clone(None) is None
    words = ["hot", "dot", "dog", "lot", "log", "cog"]
    assert ladder_length("hit", "cog", words) == 5 and ladder_length("hit", "cog", words[:-1]) == 0
