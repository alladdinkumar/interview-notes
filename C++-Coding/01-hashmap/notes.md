### In C++
- `unordered_map` is the hash map, and `map` is a balanced tree, sorted and O(log n).
- `m[key]` **creates** the key when it is missing. To look only, use `find`, `count` or `contains` (C++20).
- `reserve(n)` avoids rehashing. A rehash invalidates iterators, but not references to elements.
- There is no ready hash for `pair` or `vector`: write one, or use `map`.
