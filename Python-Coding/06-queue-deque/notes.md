### In Python
- `collections.deque`: `append`, `popleft`, `appendleft`, `pop`, all O(1). `list.pop(0)` is O(n).
- `deque(maxlen=n)` drops the oldest item by itself: ideal for "the last 100 lines".
- Between threads use `queue.Queue(maxsize=n)`, which blocks correctly.
