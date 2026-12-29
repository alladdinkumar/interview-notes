### In Python
- `@functools.cache` turns a recursion into top-down dynamic programming with one line. Arguments must be hashable.
- The recursion limit of about 1,000 applies here too. For large n use the table.
- Python integers have no size limit, so one integer can serve as a set of reachable sums.
