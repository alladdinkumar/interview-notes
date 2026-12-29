### In C++
- `a.size() - 1` on an empty vector is a huge number, because `size()` is unsigned. Convert to `int` first.
- `std::unique` does the same as problem 4. Follow it with `erase`, or the old values remain at the end.
- `int` sums can overflow: use `long long` when values reach 10⁹.
