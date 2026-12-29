### In C
- There is no library stack. An array plus an `int top` is enough, and the input length bounds its size.
- Allocate with `malloc(n * sizeof *st)`, check for `NULL`, and `free` on every return path, including the early ones.
- LeetCode's C signatures pass `returnSize` as an output pointer. Set it before returning.
