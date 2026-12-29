### In C
- Return the start and the length of a window, not a new string. The caller decides whether to copy, and nobody forgets a `free`.
- `int count[256] = {0};` sets all entries to zero. Without it the content is random.
