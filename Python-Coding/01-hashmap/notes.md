### In Python
- `dict` keeps insertion order. `set` does not promise any order.
- `collections.Counter` counts, and `defaultdict(list)` groups.
- Keys must be hashable: a `tuple` works, a `list` raises `TypeError`.
- `x in some_list` is O(n), `x in some_set` is O(1). This is the most frequent slow line in reviews.
