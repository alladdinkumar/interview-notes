### In C++
- `vector<int> best(amount + 1, amount + 1)` uses a value that is too large as "not possible". With `INT_MAX`, adding 1 overflows.
- `bitset<10001> reachable; reachable |= reachable << x;` solves the subset sum with 64 sums in each machine step.
- For memory with two keys use `vector<vector<int>>` filled with −1.
