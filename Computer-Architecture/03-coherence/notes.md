---
title: Cache coherence and false sharing
priority: 2
jd: Computer architecture / hardware, OS / kernel internals
---
## Keywords to say
several caches, one truth · MESI: modified, exclusive, shared, invalid · invalidate on write · snooping or directory · false sharing, 64 bytes · `alignas(64)` · scaling with cores · coherence concerns one address, consistency the order of several · atomic operations hold the line

## 30-second answer
Each core has its own cache, so the same line can exist several times. **Coherence** makes sure that nobody reads an old value: before a core writes, it makes the copies of the others **invalid**. The usual protocol is **MESI**: a line is modified, exclusive, shared or invalid. That is correct but costs time when cores write to the same line alternately, about 50 to 100 ns each time. Especially nasty is **false sharing**: two threads use different variables that by chance lie in the same line.

## Learn
### MESI in code
{{code: mesi.py#mesi}}

{{code: mesi.py#trace}}

### Measure false sharing
{{code: false_sharing.cpp#layout}}

Each thread counts only its **own** counter. In the first layout they lie in the same line, in the second each has its own.

## Interview questions
### What problem does cache coherence solve?
Core 1 changes x in its cache, core 2 still has the old value. Without a protocol both would work with different values for the same address.

### Which two rules must a coherent system fulfil?
**Write propagation**: a written value becomes visible to the other cores at some point. **Write serialisation**: all cores see the writes to **one** address in the same order. The order between different addresses is not part of this, that is the memory model.

### How would you validate a coherence protocol?
Many cores write and read few addresses at random, deliberately in the same cache lines, and a checker compares with a simple model. Plus **litmus tests**: tiny programs for two to four cores whose permitted results are known. Count which transitions between states were seen, since a rare transition that never ran is untested. Mix in evictions, DMA and changes of frequency.

### Explain MESI.
**M**: only here, changed, memory is old. **E**: only here, unchanged, so writing needs no message. **S**: several may have it, only reading. **I**: not valid. Writing on S sends an invalidation to all others.

### What do MOESI and MESIF add?
**O** (owned, AMD): a changed line may be shared without writing it back first. **F** (forward, Intel): one of the sharers answers.

### Snooping or directory?
Snooping: everyone listens to all requests, good for few cores. Directory: a list says who has the line, needed with many cores and several sockets.

### What is false sharing, and how do you find it?
The definition above. Signs: more threads make it slower although no lock is there. `perf c2c` shows the lines that move between cores. Repair: distance of 64 bytes (128 on some processors), or count locally and add up at the end.

### Coherence or consistency?
Coherence: all see the changes of **one** address in the same order. Consistency: in which order changes to **different** addresses become visible. For the latter see memory ordering.

### Why does an atomic counter not scale?
Each increment needs the line exclusively. With 32 cores it travels permanently. Better: one counter per core, sum when reading.

### Is a lock faster than an atomic operation?
A free lock is itself an atomic operation or two. Under competition both suffer from the moving line, and the lock in addition from sleeping and waking.

### How do you test scaling?
Same total work with 1, 2, 4, 8 … threads, bound to cores, speed-up as a curve. Within one socket and then across two: the bend shows the price of the connection.

## Traps
- "Coherent caches make locks unnecessary."
- `volatile` as a means against races.
- Sizes measured on the laptop, while the server has two sockets.

## Lead angle
A scaling curve belongs in every performance report on parallel software. "Works with 64 cores" is not a statement about performance. "Reaches 70 per cent of linear speed with 64 cores" is.
