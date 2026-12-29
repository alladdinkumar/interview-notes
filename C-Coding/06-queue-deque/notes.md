### In C
- The circular buffer is **the** embedded and driver question. Know it by heart: head, size, modulo.
- With a capacity that is a power of two, `& (capacity - 1)` replaces the slower `%`.
- An array of n entries is enough for a monotonic deque, because each index enters only once. `head` and `tail` only grow.
