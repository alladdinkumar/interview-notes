import random
from collections import deque


class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right


# @@ diameter
def diameter(root):
    best = 0

    def depth(node):
        nonlocal best
        if not node:
            return 0
        left, right = depth(node.left), depth(node.right)
        best = max(best, left + right)          # longest path through this node, in edges
        return 1 + max(left, right)             # what the parent needs

    depth(root)
    return best


# @@ level-order
def level_order(root):
    levels, queue = [], deque([root] if root else [])
    while queue:
        level = []
        for _ in range(len(queue)):             # exactly one level is waiting now
            node = queue.popleft()
            level.append(node.value)
            queue.extend(child for child in (node.left, node.right) if child)
        levels.append(level)
    return levels


# @@ valid-bst
def is_valid_bst(node, low=float("-inf"), high=float("inf")):
    if not node:
        return True
    return (low < node.value < high
            and is_valid_bst(node.left, low, node.value)
            and is_valid_bst(node.right, node.value, high))


# @@ common-ancestor
def common_ancestor(root, p, q):
    if not root or root is p or root is q:
        return root
    left = common_ancestor(root.left, p, q)
    right = common_ancestor(root.right, p, q)
    return root if left and right else left or right


# @@ kth-smallest
def kth_smallest(root, k):
    stack, node = [], root
    while stack or node:
        while node:                             # go left as far as possible
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.value
        node = node.right
    return None
# @@ end


if __name__ == "__main__":
    def insert(node, value):
        if not node:
            return Node(value)
        if value < node.value:
            node.left = insert(node.left, value)
        else:
            node.right = insert(node.right, value)
        return node

    a = Node(1, Node(2, Node(4), Node(5)), Node(3))
    assert diameter(a) == 3 and diameter(None) == 0 and diameter(Node(1)) == 0
    assert level_order(a) == [[1], [2, 3], [4, 5]] and level_order(None) == []
    assert common_ancestor(a, a.left.left, a.left.right) is a.left
    assert common_ancestor(a, a.left, a.left.right) is a.left and common_ancestor(a, a.left.left, a.right) is a
    trap = Node(5, Node(1), Node(7, Node(4), Node(8)))        # 4 is right of 5, but smaller
    assert not is_valid_bst(trap) and is_valid_bst(None) and not is_valid_bst(Node(1, Node(1)))
    random.seed(1)
    for _ in range(100):
        values = random.sample(range(50), random.randint(1, 15))
        root = None
        for v in values:
            root = insert(root, v)
        assert is_valid_bst(root)
        assert [kth_smallest(root, k) for k in range(1, len(values) + 2)] == sorted(values) + [None]
