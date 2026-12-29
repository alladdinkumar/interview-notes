### In C
- One row as `calloc(n + 1, sizeof(int))` replaces the table. For the text itself you need the full table: one block with `dp[i * (n + 1) + j]`.
- Return a palindrome as start and length.
- `strlen` in the loop condition makes a loop O(n²). Call it once.
