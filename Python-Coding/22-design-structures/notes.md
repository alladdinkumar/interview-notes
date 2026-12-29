### In Python
- `OrderedDict` with `move_to_end` and `popitem(last=False)` is an LRU cache in ten lines. `functools.lru_cache` is the ready one. Know the manual version with nodes as well.
- `threading.Condition` contains its lock. `wait_for(predicate)` contains the loop.
- In real code use `queue.Queue(maxsize=n)`, which has `shutdown()` since 3.13.
