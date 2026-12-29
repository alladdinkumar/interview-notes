### In Python
- `heapq` works on a plain list and is always a **min**-heap. For a max-heap store negative numbers. Python 3.14 added `heappush_max` and related functions.
- `heapq.heapify(a)` is O(n). `heapq.nlargest(k, a)` solves top k in one line. Know what it does.
- Store tuples `(priority, counter, item)`. The counter decides ties, so that items are never compared.
