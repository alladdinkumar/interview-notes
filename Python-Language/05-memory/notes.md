---
title: Memory and garbage collection
priority: 2
jd: Python, Benchmarking and profiling
---
## Keywords to say
reference counting · cyclic garbage collector · generations · weak reference · objects live on the heap · small integers are cached · leak = still referenced · `tracemalloc`, snapshot, compare · memory may not go back to the system · `__slots__`

## 30-second answer
CPython counts the **references** to each object and frees it at once when the count is 0. Objects that refer to each other in a circle never reach 0, so a **garbage collector** looks for such cycles from time to time. A "leak" in Python nearly always means that something still holds a reference: a global list, a cache without a limit, a listener that was never removed. I find it with `tracemalloc`: take a snapshot, run the action many times, take another one, compare.

## Learn
### How it works
| Part | Task |
|---|---|
| Reference count | Frees immediately, handles most objects |
| Cyclic collector | Finds unreachable circles, works in generations: young objects are checked often, old ones rarely |
| Small-object allocator | Takes memory from the system in large blocks and hands out small pieces |

Each number, string and list element is a full object. An `int` needs 28 bytes, and a list stores only 8-byte references to its elements. For millions of numbers use `array` or NumPy.

### See it
{{code: memory.py#cycle}}

### Find a leak
{{code: memory.py#leak}}

### Usual causes
- Module-level lists, dicts and caches that only grow.
- `lru_cache(maxsize=None)`, or `lru_cache` on a method, which keeps every `self`.
- Exceptions that are stored: the traceback keeps all local variables of each frame.
- Event handlers and closures that hold a large object.
- Memory in C extensions, which `tracemalloc` does not see. Then compare with the process size (RSS).

## Interview questions
### How does Python manage memory?
Private heap, reference counting, plus a cyclic collector for circles. Small objects come from an own allocator, large ones directly from the system.

### Why is a garbage collector needed if there is reference counting?
Because of cycles: a parent knows its child and the child its parent. When nobody else knows them, both counts are still 1.

### What does `del x` do?
It removes the **name** and lowers the count by one. The object is freed only if this was the last reference.

### The process uses 2 GB after the peak, although the objects are gone. Why?
Freed memory goes back to Python's allocator, which keeps blocks for reuse. A block can be returned only if it is completely empty, and fragments prevent that. To be sure that memory is released, run the heavy step in its own process.

### How would you find a memory leak in a service?
1. Watch RSS under constant load for hours: does it grow without end, or level off? 2. Take `tracemalloc` snapshots before and after N requests and compare by line. 3. Ask who refers to the objects: `gc.get_referrers` or `objgraph`. 4. Fix, and repeat the same soak test.

### What is a weak reference?
A reference that does not count. The object may disappear, then the weak reference gives `None`. `WeakValueDictionary` is a good cache for objects that somebody else owns.

### When would you switch the collector off?
Rarely. Some services call `gc.freeze()` after start-up, before `fork`, or tune thresholds to avoid pauses. Only with a measurement before and after.

### Has the collector changed lately?
Yes, and it is a good story about regression testing. Python 3.14 first came with an **incremental** collector for shorter pauses. Reports from production showed clearly higher memory use, and it was taken back in a later 3.14 update and for 3.15.

### `__del__`: a good place for cleanup?
No. It is not certain when it runs, or whether it runs at interpreter exit. Use a context manager.

### Stack or heap?
In CPython all objects live on the heap. Frames hold only references to them.

## Traps
- `sys.getsizeof(list)` counts the list, not its elements.
- Calling a rising RSS in the first minutes a leak. Caches need time to fill.
- `a is b` for small numbers: −5 to 256 are cached, larger ones not necessarily.

## Lead angle
A soak test needs a clear rule before it starts, for example "less than 2% growth of RSS per hour after the first hour". Otherwise the discussion about the curve takes longer than the test.
