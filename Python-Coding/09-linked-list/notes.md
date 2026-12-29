### In Python
- There is no simple linked list in the library. `collections.deque` covers the practical cases.
- Use `is` to compare nodes, not `==`.
- Multiple assignment is short but easy to get wrong: `node.next, prev, node = prev, node, node.next`. The right side is read first, then assigned from left to right.
