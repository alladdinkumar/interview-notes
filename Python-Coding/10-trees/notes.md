### In Python
- The recursion limit is about 1,000 calls. A chain of 2,000 nodes raises `RecursionError`, so mention the version with a stack.
- `nonlocal best` lets the inner function change the answer of the outer one.
- `float("-inf")` and `float("inf")` are safe limits for any integer.
