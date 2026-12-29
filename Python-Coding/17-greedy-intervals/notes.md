### In Python
- Lists and tuples sort by the first element, then the second. For the end: `sorted(x, key=lambda i: i[1])`.
- The key function is called once per element, so it may cost a little.
