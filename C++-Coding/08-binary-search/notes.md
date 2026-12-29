### In C++
- `lower_bound` gives the first element not less than the value, `upper_bound` the first greater one. Both return iterators.
- `binary_search` only says yes or no.
- On a `set` or `map` use the **member** function `s.lower_bound(x)`. The free function is O(n) there.
- `partition_point` is binary search with a condition. `std::midpoint` avoids the overflow.
