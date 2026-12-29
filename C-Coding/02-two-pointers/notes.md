### In C
- An array passed to a function is only a pointer, so the length is always a separate parameter.
- Use signed `int` for `right`, because `n - 1` with an unsigned type and `n = 0` wraps around.
- A comparison function for `qsort` should not return `a - b` for large values, since it can overflow. Use `(a > b) - (a < b)`.
