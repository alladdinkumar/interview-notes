### In C++
- A table: `vector<vector<int>> dp(m + 1, vector<int>(n + 1))`. One row is enough for the length.
- `lower_bound` on the tails, `upper_bound` when equal values are allowed.
- Compare `int` with `size()` carefully: convert `size()` to `int` once at the start.
