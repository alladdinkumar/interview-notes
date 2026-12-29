### In Python
- A plain `list` is the stack: `append`, `pop`, and `st[-1]` to peek. All O(1) amortised.
- An empty list is falsy, so `while st and ...` is the usual guard. `pop()` on an empty list raises `IndexError`.
- `//` rounds down, not towards zero: `-7 // 2` is `-4`. Use `int(a / b)` when the question says truncate.
