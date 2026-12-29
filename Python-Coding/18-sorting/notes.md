### In Python
- `sorted(a, key=...)` and `a.sort()`: stable, O(n log n), very fast for data that is partly sorted.
- Several keys: `key=lambda p: (-p.score, p.name)`. For mixed directions with text, sort twice and use the stability.
- `functools.cmp_to_key` turns a comparison function into a key.
