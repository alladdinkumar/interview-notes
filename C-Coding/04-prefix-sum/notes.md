### In C
- When the possible sums have a small range, an array with an **offset** replaces the hash map: `first[total + n]`.
- For free sums without a map: sort the prefix sums, or use the open addressing map from the hash map topic.
- `memset(a, -1, size)` works for −1 and 0 only, because it sets bytes and not integers.
