---
title: Caches
priority: 1
jd: Computer architecture / hardware, Benchmarking and profiling
---
## Keywords to say
locality in time and space · line of 64 bytes · sets, ways, tag, index, offset · hit, miss: compulsory, capacity, conflict · AMAT · write-back, write-through · inclusive · prefetcher · L1 about 1 ns, L2 4, L3 10 to 40, RAM 100 · working set · structure of arrays

## 30-second answer
Memory is about a hundred times slower than the core, so there are several levels of **cache**. They work because programs use the same data again (**locality in time**) and neighbouring data soon (**in space**). Data move in **lines of 64 bytes**. The address is divided into tag, set and offset, and a line can lie only in the few **ways** of its set. Misses are of three kinds: first access, too small, or conflict in the set. For performance this means: compact data, continuous access, and work in blocks that fit into the cache.

## Learn
### A cache in 25 lines
{{code: cache.py#cache}}

### What it shows
{{code: cache.py#experiments}}

### Average access time
**AMAT = hit time + miss rate × miss penalty.** With 1 ns, 5 per cent and 100 ns: 6 ns. If the miss rate falls to 2 per cent: 3 ns, twice as fast without a faster processor.

## Interview questions
### Why do caches work at all?
Because of locality. Loops, arrays and often used variables ensure that a small part of the data receives most accesses.

### How is an address divided?
64-byte line: the lowest 6 bits are the offset. 64 sets: the next 6 bits the index. The rest is the tag, for comparison. Example: L1 with 32 KB, 8 ways, 64 bytes: 32768 / (8 × 64) = 64 sets.

### Direct mapped, set associative, fully associative?
One possible place, a few, or all. More ways reduce conflicts but cost energy and time. Usual are 8 to 16.

### What are the three kinds of misses?
**Compulsory**: first access. Help: loading ahead. **Capacity**: data larger than the cache. Help: smaller data, blocks. **Conflict**: too many lines in the same set. Help: other step size, more ways.

### Write-through or write-back?
Write-through: writes at once to the next level, simple, lots of traffic. Write-back: only when the line is removed, marked by a dirty bit. That is the usual case.

### Why is a step size of a power of two sometimes especially slow?
All accesses fall into the same few sets. So a matrix with 1024 columns can be slower than one with 1025.

### Array of structures or structure of arrays?
If a loop needs only one field, the other fields of the structure fill the lines for nothing. With one array per field each loaded byte is used.

### How do you measure the size of the caches yourself?
Read an array in random order and increase its size. The time per access jumps when L1, L2 and L3 are exceeded.

### What does a prefetcher do?
It recognises regular steps and loads ahead. That is why continuous reading is so quick, and pointers through a linked list so slow. For latency benchmarks use random order, otherwise you measure the prefetcher.

### Which counters show cache problems?
`perf stat -e cache-references,cache-misses,L1-dcache-load-misses,LLC-load-misses`. Always relate them to the number of instructions: misses per 1,000 instructions (MPKI).

### How do neighbours on the same machine influence my benchmark?
They push your lines out of the shared L3 and use memory bandwidth. Therefore isolate the machine, or measure the disturbance on purpose.

## Traps
- "Cache hit rate 95 per cent is good": with 100 times the penalty the 5 per cent dominate.
- Measuring with a tiny amount of data that fits into L1.
- Confusing the CPU cache with the page cache or Redis.

## Lead angle
Vary the **amount of data** in each benchmark, not only the number of threads. A curve with three steps explains more about a system than ten single numbers.
