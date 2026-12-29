---
title: Memory: use, leaks, allocation
priority: 2
jd: Benchmarking and profiling, OS / kernel internals
---
## Keywords to say
RSS, virtual, PSS, heap · leak or cache or fragmentation · sawtooth in garbage collected languages: watch the low points · soak test · heap snapshot, compare two · allocation rate · working set · OOM killer · valgrind, ASan, tracemalloc, heaptrack

## 30-second answer
For memory I separate three questions. **How much** is used: resident set, heap, and the container limit. **Does it grow**: a soak test with constant load, where I look at the low points after garbage collection, not at the peaks. **How often is memory requested**: a high allocation rate costs CPU and causes pauses, even without a leak. To find a leak I take two snapshots under load, some time apart, and compare **which type has grown and who holds it**. Growth alone does not prove a leak: it can be a cache, or fragmentation.

## Learn
### Find a leak by comparing snapshots
{{code: leak.py#leak}}

### Terms
| Term | Meaning |
|---|---|
| Virtual (VSZ) | reserved addresses, often huge and harmless |
| Resident (RSS) | really in RAM, including shared pages |
| PSS | like RSS, shared pages divided among the users |
| Heap | what the program requested, a part of RSS |
| Working set | what is really used at present |

### Decide what the growth is
| Picture | Probably |
|---|---|
| grows and then stays level | cache or pool being filled |
| low points rise steadily with the number of requests | leak |
| heap constant, RSS grows | fragmentation, or native memory |
| steps at certain actions | large objects, sessions, uploads |

## Interview questions
### How do you find a memory leak in a long-running service?
Constant load over hours, graph of RSS and heap. If the low points rise: two snapshots, compare counts and sizes per type, follow the references from the growing objects to the root. Repeat after the fix with the **same** load and duration.

### How can there be leaks with garbage collection?
Objects that are still referenced but no longer needed: static maps, caches without a limit, event listeners that are not removed, thread locals, closures.

### What does the OOM killer do?
If Linux has no memory left, it ends a process, chosen by a score that mostly follows memory use. In a container the limit of the cgroup counts: exit code 137, `OOMKilled`. See `dmesg` or the pod status.

### Memory does not fall after `free`. Is it a leak?
Not necessarily. The allocator keeps freed blocks for the next request, and gives back only complete regions. Check with repeated load: if it stays level, it is fine.

### Which tools do you use for C and C++?
AddressSanitizer with LeakSanitizer in tests (about twice as slow), Valgrind without a rebuild (20 to 50 times slower), heaptrack or massif for the course over time, and `jemalloc` profiling in production.

### How do pauses of the garbage collector show?
As single slow requests: p50 is fine, p99 is not. Compare the GC log with the latency graph on one time axis. Fix: fewer short-lived objects, suitable heap size, another collector.

### What is the working set, and why does it matter for performance?
The memory that is used in a period. If it fits into the cache, code is fast. If it does not fit into RAM, the system swaps and becomes slower by orders of magnitude.

### How do you choose memory limits for a container?
Measure the peak under realistic load plus a soak test, add a reserve of perhaps 20 to 30 per cent, and set request and limit equal for important services. The runtime must know the limit, for example `MaxRAMPercentage` in Java.

### How long should a soak test run?
Until the smallest leak that matters would be visible above the noise. Example: 1 KB per request at 100 requests per second is about 8.6 GB per day, visible after a few minutes. 10 bytes per request need hours. Higher load shortens it.

## Traps
- Free memory near zero on Linux is normal: it is the page cache. Look at `available`.
- Snapshots before the warm-up.
- "Restart every night" as the solution.

## Lead angle
Put memory growth per 1,000 requests in the report of each soak test and set a limit for it. A number that is tracked from release to release finds small leaks before they become an incident at the weekend.
