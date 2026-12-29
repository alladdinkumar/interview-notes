---
title: Operating system scenarios
priority: 1
jd: OS / kernel internals, Performance / load testing, Defect management / RCA
---
## Keywords to say
symptom, resource, evidence, cause · waiting or calculating? · one thread or all? · user or system time · since when, what changed · compare good and bad · save the dump first

## 30-second answer
I divide each case with one question: is the program **calculating** or **waiting**? If it calculates, a CPU profile shows where. If it waits, the question is for what: lock, disk, network, memory, or its turn on the CPU. The states of the threads, `R`, `S` or `D`, and a thread dump answer that in a minute. Then I name the mechanism of the operating system behind it, prove it with a counter, and propose repair and test.

## Learn
### Decision table
| CPU | Threads | Look at |
|---|---|---|
| high, user | R | profile: algorithm, busy loop |
| high, system | R | system calls, locks, page faults, interrupts |
| low | S at a lock | contention, deadlock, thread dump |
| low | S at a socket | slow partner, pool |
| low | D | disk, swapping, network storage |
| jumps | R and waiting | throttling by the container limit |

## Interview questions
### Twice as many threads, but not more throughput. Why?
Limit by a common lock (Amdahl), all cores already busy, memory bandwidth, a pool behind it, false sharing. Measure throughput with 1, 2, 4, 8, 16 threads. The shape of the curve shows it: flat means a limit, falling means conflict.

### The program is fast alone and slow together with others. Why?
Shared resources: last-level cache, memory bandwidth, disk, CPU time, page cache. Compare counters alone and together.

### Latency has spikes at regular intervals. What could it be?
Every few seconds: garbage collection, writing back dirty pages, log rotation. Every minute: cron. Every 100 ms: CPU quota. Lay the spikes over the metrics on one time axis.

### After an update the service uses 30 per cent more CPU with the same load. How do you proceed?
Confirm by a comparison on the same machine, then profile of both, differential flame graph. Check also: kernel, compiler options, libraries, security patches, log level.

### The first request after a pause is slow. Why?
Pages were swapped out or dropped from the cache, connections closed by timeout, CPU in deep sleep, JIT code removed, container scaled to zero.

### A test hangs once in a hundred runs. What do you do?
Timeout with automatic thread dump of **all** threads. Run it in a loop with load on the machine. Build with ThreadSanitizer. Usual causes: lost wake-up, missing `close`, wrong lock order.

### A process has 4 GB virtual and 200 MB resident. Is that a problem?
No. Only addresses are reserved. Resident memory and its growth count.

### The machine has crashed with a blue screen or panic. What now?
Save the dump, note the code and the module, group equal cases by the call stack, look for what is new: driver, update, hardware. Try to reproduce in a virtual machine with Driver Verifier or KASAN.

### Why does copying many small files take so much longer than one large one?
Each needs opening, metadata, rights, closing, on a network also round trips, and possibly a virus scan. So the time per **file** dominates, not per byte.

### How would you design a stress test for an operating system or a driver?
Dimensions: CPU, memory, disk, network, number of processes, start and stop, sleep, hot plug. Combine load with failures, run for days, watch leaks (pool, handles), and check **correctness** of data at the same time.

### How do you compare two kernels or operating systems fairly?
Same hardware, same BIOS settings, same compiler, same power plan, several restarts, alternately. Report micro and application results separately.

### What is different on a machine with many cores?
Locks and false sharing become visible, memory is distributed (NUMA), interrupts need distribution. So test with the core number of the customers, not with that of the laptop.

## Traps
- Naming a cause without saying how you would prove it.
- "More threads" as a standard solution.
- Overlooking that the measuring tool itself needs resources.

## Lead angle
From each solved case take one number that would have shown it earlier, and put it on the dashboard: length of the run queue, throttled periods, waiting time for locks. After ten cases you have monitoring that suits your product.
