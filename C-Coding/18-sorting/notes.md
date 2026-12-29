### In C
- `qsort(a, n, sizeof *a, compare)`: the comparison returns less than, equal to or greater than 0.
- Safe comparison: `(x > y) - (x < y)`. Subtraction overflows for large values.
- `qsort` is not promised to be stable. Add the original index as the second key when it matters.
