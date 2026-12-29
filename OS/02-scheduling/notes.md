---
title: CPU scheduling
priority: 2
jd: OS / kernel internals, Performance / load testing
---
## Keywords to say
preemptive · time slice · throughput against response time · FCFS, SJF, round robin, priority, multi-level feedback · starvation, ageing · Linux: CFS, since 6.6 EEVDF, fair by weight · nice · real time: FIFO, RR, deadline · affinity · priority inversion · run queue

## 30-second answer
The scheduler decides which ready task gets the CPU and for how long. There is a conflict between **throughput**, few switches, and **response time**, frequent switches. Classic methods are first come first served, shortest job first, round robin and priorities. Linux divides time **fairly by weight**: with `nice` a task gets a larger or smaller share. Since version 6.6 it uses **EEVDF**, which also considers a deadline for each task. For performance work the important value is the **waiting time in the run queue**: a task that is ready but does not run.

## Learn
### Compare the methods
{{code: schedule.py#methods}}

{{code: schedule.py#result}}

Shortest first gives the lowest average, but needs to know the length and lets long jobs starve. Round robin starts everyone soon, which feels quick, but finishes later on average.

### Linux classes
| Class | For |
|---|---|
| `SCHED_OTHER` | normal programs, share by nice |
| `SCHED_BATCH`, `SCHED_IDLE` | background work |
| `SCHED_FIFO`, `SCHED_RR` | real time, before all normal tasks |
| `SCHED_DEADLINE` | guaranteed time per period |

## Interview questions
### Preemptive or cooperative?
Preemptive: the kernel takes the CPU away after a time. Cooperative: the task gives it up itself, as in an event loop, so one long calculation blocks all.

### How does Linux schedule normal tasks?
Each has a virtual running time, which grows more slowly with higher weight. The one that has received least gets its turn. EEVDF adds a virtual deadline, so tasks that need quick reactions are served earlier.

### What is the convoy effect?
With first come, first served, one long job holds up many short ones behind it, and the average waiting time rises sharply. The same happens behind a lock that is held for long, or in a queue of requests with one slow one. Remedy: time slices, separate queues for short and long work.

### What is starvation, and what helps?
A task never gets its turn because more important ones always arrive. Ageing helps: priority grows with waiting time.

### What is priority inversion?
A low-priority task holds a lock that a high-priority one needs, and a medium one keeps the low one from running. Solution: priority inheritance. Famous case: the Mars Pathfinder.

### How do you choose the time slice?
Long against the switching cost and short enough for quick reactions, a few milliseconds.

### What is CPU affinity?
Tying a task to certain cores. It keeps caches warm and measurements quiet. Danger: two busy tasks on the same core while others are idle.

### What are voluntary and involuntary context switches?
Voluntary: the task waits, for example for the disk. Involuntary: its time was up. Many involuntary ones mean competition for the CPU. `pidstat -w 1`.

### How do you see that tasks are waiting for the CPU?
`vmstat`, column `r`, above the number of cores. `/proc/pressure/cpu`. `runqlat` with eBPF shows the distribution of waiting time.

### How are CPU limits of containers related to this?
With a quota, for example 50 ms per 100 ms, all threads together use it up. With 8 threads it is gone after 6 ms, and the container then waits 94 ms. Requests get slow although the average use looks low.

### How is Windows different?
32 priorities, the highest ready one always runs, with a temporary boost for example after input. On processors with different cores, the kernel uses hints from the hardware.

## Traps
- "nice −20 makes a program faster": only when there is competition.
- Real-time priority with an endless loop blocks the core.
- Hyper-threads are not full cores.

## Lead angle
If p99 is poor while the CPU is at 40 per cent on average, look at throttling and the run queue in intervals of less than a second. The average over a minute hides exactly the bursts that customers feel.
