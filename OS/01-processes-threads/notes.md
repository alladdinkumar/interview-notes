---
title: Processes and threads
priority: 1
jd: OS / kernel internals
---
## Keywords to say
own address space or shared · PCB · context switch: registers, page table, cold cache · `fork`, copy on write, `exec` · IPC: pipe, socket, shared memory · user threads, kernel threads, coroutines · CPU-bound or I/O-bound · isolation against cost · crash of one thread ends the process

## 30-second answer
A **process** is a running program with its own address space, files and rights. A **thread** is a path of execution inside it: threads share memory and files but have their own stack and registers. Threads are cheaper and communicate easily by shared memory, and for the same reason they can damage each other's data. Processes are isolated, so a crash affects only one. I choose processes for **safety and isolation**, such as browser tabs or test workers, and threads for **shared data** and many simultaneous waits.

## Learn
### What is shared?
| | Threads of one process | Processes |
|---|---|---|
| Code, heap, global data | shared | separate |
| Open files | shared | copied at `fork` |
| Stack, registers | own | own |
| Crash | ends all | only one |
| Switching | cheaper, same page table | dearer, TLB affected |
| Communication | variables with locks | pipe, socket, shared memory |

### Seen in C
{{code: fork.c#fork}}

### Which model for which work?
| Work | Model |
|---|---|
| calculating | as many processes or threads as cores |
| waiting for network | event loop, coroutines, or many threads |
| foreign or unsafe code | own process |

## Interview questions
### What is the difference between a process and a thread?
Address space: own or shared. Then the consequences: cost, communication, safety. Finish with an example, such as a browser with a process per page.

### What happens in a context switch?
The kernel saves the registers, chooses the next task and loads its registers. For another process the page table changes as well. Direct cost about 1 to 5 µs. The indirect cost, cold caches and TLB, is often larger.

### What does `fork` do?
It makes a copy of the process. The memory is copied only when one side writes (**copy on write**). It returns twice: 0 in the child, the child's ID in the parent. `exec` then loads another program.

### Why is `fork` dangerous in a program with threads?
Only the calling thread is copied. If another held a lock, it stays locked for ever in the child. So call only `exec` afterwards, or use `spawn`.

### Which states does a process have?
New, ready, running, waiting, ended. In Linux: R, S, D, T, Z.

### How do processes communicate?
Pipe, named pipe, Unix or network socket, shared memory with a semaphore (fastest), message queue, signal, file. Choose by amount of data, relationship and whether they may later run on different machines.

### What is a coroutine or goroutine?
A task that is managed by the program and not by the kernel. It gives up control when it waits. A few KB each, so hundreds of thousands are possible. Go distributes goroutines over a few kernel threads.

### How many threads should a pool have?
For calculation: number of cores. For waiting: cores × (1 + waiting time / calculating time), limited by what the systems behind it can bear. Then measure.

### What are orphans, zombies, daemons?
Orphan: the parent has ended, PID 1 takes it over. Zombie: ended, but the parent has not asked for the result. Daemon: background process without a terminal.

### Why does a test runner use processes and not threads?
A crash or global state in one test does not affect others. And in Python the global lock otherwise prevents real parallel calculation.

## Traps
- "Threads are always faster."
- More threads than useful: switching and memory (1 to 8 MB of reserved stack each).
- Forgetting that open files are inherited.

## Lead angle
Ask developers which model a service has **before** load testing. A pool of 50 threads with 200 ms waiting has a maximum of 250 requests per second. The test only needs to confirm this.
