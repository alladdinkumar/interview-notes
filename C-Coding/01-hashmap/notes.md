### In C
- There is no map in the library. For small keys use an array as the map (`count[256]`). Otherwise write open addressing: about 25 lines, shown in problem 1.
- Choose a size that is a power of two and at least twice the number of items, so that `hash & (size - 1)` finds the slot and runs stay short.
- Cast to `unsigned char` before using a `char` as an index. A plain `char` may be negative.
- Often sorting with `qsort` is shorter than a map and good enough. Say that you know the difference: O(n log n).
