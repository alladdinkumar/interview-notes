### In C++
- `std::partial_sum` or `std::inclusive_scan` from `<numeric>` build prefix sums.
- Use `long long` for the running sum. Signed overflow is undefined behaviour, not a wrap-around.
- `seen[total - k]` inserts a zero entry for each miss. Correct, but it costs memory. `find` avoids it.
