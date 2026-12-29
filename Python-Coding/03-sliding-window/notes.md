### In Python
- `s[i:j]` copies. Do not cut a slice in each step, or O(n) becomes O(n·k). Keep indexes, and cut once at the end.
- `Counter` returns 0 for missing keys and does not create them.
