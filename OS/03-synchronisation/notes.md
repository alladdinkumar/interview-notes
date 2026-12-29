---
title: Synchronisation
priority: 1
jd: OS / kernel internals, C / C++
---
## Keywords to say
race condition, critical section · mutex: owner · semaphore: counter · condition variable: check in a loop, spurious wake-up · spinlock: short, no sleeping · read-write lock · atomic, compare-and-swap, ABA · false sharing · lock contention · futex · ThreadSanitizer

## 30-second answer
A **race condition** exists when the result depends on the timing of threads that share data. I protect the critical section with a **mutex**: only one thread at a time, and only the owner unlocks. A **semaphore** counts, and so limits how many may enter. With a **condition variable** a thread waits for a state, always in a loop, as it can wake up without reason. For single counters **atomic** operations are enough. The best solution is often to share less: own data per thread or messages through a queue. I look for races with **ThreadSanitizer**, since tests alone find them only by luck.

## Learn
### A bounded queue for producers and consumers
The most popular task in interviews. Two conditions, one mutex, and a proper end.

{{code: queue.cpp#queue}}

### Which tool for what?
| Tool | For | Careful |
|---|---|---|
| Mutex | protect data | keep it short, no I/O inside |
| Read-write lock | many readers, few writers | writers can starve, not free of cost |
| Semaphore | at most N at once | no owner |
| Condition variable | wait for a state | loop, change under the mutex |
| Spinlock | very short, in the kernel | wastes CPU, never sleep inside |
| Atomic | counter, flag | several values together are not atomic |
| Barrier | all have reached a point | one missing blocks everyone |

### Compare-and-swap
{{code: queue.cpp#cas}}

## Interview questions
### What is a race condition? Give an example.
`count++` is read, add, write. Two threads both read 5 and both write 6. One is lost. In products: the last ticket is sold twice.

### What is the difference between a mutex and a semaphore?
A mutex has an owner and protects a section. A semaphore is a counter: anyone may raise it, so it is also good for signalling between threads.

### Why must the condition be checked in a loop?
Threads can wake up without a signal, and another thread can be faster and take the element. After waking, the condition may be false again.

### Spinlock or mutex?
A mutex lets the thread sleep, which costs two context switches. A spinlock keeps asking. It is worth it only if waiting is shorter than the switch, and in kernel code that may not sleep.

### What does atomic mean? What is compare-and-swap?
Atomic: nobody sees an intermediate state. Compare-and-swap: "if the value is still A, set B", in one step by the CPU. If it fails, read again and repeat. It is the basis of lock-free structures.

### What is the ABA problem?
The value was A, became B, and is A again. Compare-and-swap does not notice. Solution: a counter as version next to it.

### What is false sharing?
Two threads change **different** variables that lie in the same cache line of 64 bytes. The line moves back and forth between the cores. Solution: put them apart with `alignas(64)`.

### How do you find races?
ThreadSanitizer in the pipeline (5 to 15 times slower), stress tests with many repetitions and more threads than cores, artificial pauses at critical points, review of all shared data.

### How do you recognise lock contention under load?
Throughput stops growing with more threads while the CPU is not busy. Many voluntary context switches, `futex` in strace, off-CPU profile. Solutions: shorter section, several locks, per-thread data.

### What is a futex?
The Linux basis for locks: without competition everything happens in user space with an atomic operation, and only for waiting does the kernel help.

### What does thread-safe mean?
Correct with simultaneous calls without extra protection by the caller. Two thread-safe calls in a row are together **not** atomic: `if (!q.empty()) q.pop()`.

## Traps
- `volatile` in C or C++ is no synchronisation.
- Double-checked locking without atomics.
- `sleep` as a repair for a race.

## Lead angle
When a flaky test turns up, ask first whether it is a real race in the **product**. A flaky test is sometimes the only visible sign of a defect that hits a customer once a month.
