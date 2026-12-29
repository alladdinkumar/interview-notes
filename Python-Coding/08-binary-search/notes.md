### In Python
- `bisect.bisect_left` is the lower bound, `bisect_right` the first position **after** equal values.
- Both accept `key=` since 3.10, so you can search on the answer: `bisect_left(range(1, n), True, key=ok)`.
- `//` rounds down, which is what the template needs.
