### In C++
- `push_back` copies the path into the result, so no extra step is needed.
- Pass `path` and `out` by reference, or use a lambda. C++23 allows a lambda to call itself: `auto go = [&](this auto&& go, int i) { ... }`. Before that, pass it to itself or use `std::function`.
- `next_permutation` on a sorted range gives all orders, without duplicates for equal values.
