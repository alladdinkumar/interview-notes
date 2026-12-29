---
title: Performance triage
priority: 1
jd: Linux / Unix, Performance / load testing, Monitoring / observability
---
## Keywords to say
USE: utilisation, saturation, errors · load average counts R and D · run queue · iowait · `vmstat 1`: r, b, si, so, us, sy, wa, st · `available`, not `free` · PSI: pressure · steal · await, queue · `perf`, eBPF · before and after, one change

## 30-second answer
With an unknown slow machine I take **60 seconds** for an overview before I form a theory. `uptime` for the trend of the load, `dmesg` for errors, `vmstat 1` for CPU, run queue and swapping, `mpstat` for a single busy core, `iostat -xz 1` for disks, `free -m`, `ss -s` and `sar -n DEV 1` for the network, and `top`. I go by **USE**: for each resource its utilisation, saturation and errors. After that I know which resource is the limit, or that it is none and the program is waiting for something else, such as a lock or another service.

## Learn
### The first minute
| Command | Look at |
|---|---|
| `uptime` | load over 1, 5, 15 minutes: rising or falling? |
| `dmesg -T \| tail` | OOM, disk errors, dropped packets |
| `vmstat 1` | `r` above the number of cores, `si`/`so` not zero, `wa`, `st` |
| `mpstat -P ALL 1` | one core at 100 %, the rest idle |
| `pidstat 1` | which process, over time |
| `iostat -xz 1` | `r_await`, `w_await`, `aqu-sz`, `%util` |
| `free -m` | `available` |
| `sar -n DEV 1`, `sar -n TCP,ETCP 1` | throughput, retransmissions |
| `top` | does it fit with the rest? |

### Read the combinations
| Picture | Probably |
|---|---|
| high load, CPU busy, `r` high | not enough CPU, or a busy loop |
| high load, CPU idle, `b` high, state D | disk or network storage |
| `sy` higher than `us` | many system calls, locks, small I/O |
| `st` above a few per cent | the host of the virtual machine is overbooked |
| `si`/`so` all the time | too little memory, thrashing |
| everything idle, answers slow | waiting: locks, pool, another service |

### Save evidence automatically
{{code: triage.sh#snapshot}}

## Interview questions
### What is load average?
The average number of tasks that are running, waiting for a CPU, **or in uninterruptible sleep (D)**, over 1, 5 and 15 minutes. Compare it with the number of cores. On Linux a high load does not automatically mean a busy CPU.

### High load but low CPU use. Why?
Tasks in state D: slow disk, NFS that hangs, swapping. `ps -eo state,pid,comm | awk '$1=="D"'`, then `iostat -xz 1` and `dmesg`.

### What does iowait really mean?
The CPU was idle **and** at least one task was waiting for a disk. So it is a kind of idle time. A busy CPU can hide a disk problem, and a low value proves nothing.

### `free` shows almost no free memory. A problem?
No. Linux uses spare memory as page cache and gives it back on demand. Look at `available`, at `si`/`so`, and at memory pressure.

### What is PSI?
Pressure stall information, in `/proc/pressure`: the share of time in which tasks waited for CPU, memory or I/O. Better than utilisation, because it measures the **waiting** directly.

### What is the USE method?
For each resource ask for utilisation, saturation and errors. It is for machines. For services one uses RED: rate, errors, duration.

### One core is at 100 per cent, the others idle. What now?
A part of the program runs in one thread, or all network interrupts go to one core. More cores do not help. Profile this thread. For interrupts see `/proc/interrupts`.

### What is CPU throttling in a container?
The cgroup limit is used up, and the container waits until the next period, although the machine is idle. See `cpu.stat`: `nr_throttled`. It shows as latency spikes in p99.

### Which modern tools go deeper?
eBPF tools such as `execsnoop`, `biolatency`, `runqlat`, `tcpretrans`, and `bpftrace` for own questions. Little overhead, so usable in production.

### How do you proceed after you have found the bottleneck?
One hypothesis, one change, the same load again. Then look for the **next** bottleneck, as there is always one. Write down the numbers of each step.

## Traps
- Restart before saving evidence.
- Average over five minutes hides ten seconds of full load.
- The first line of `vmstat` and `iostat` shows the average **since boot**. Ignore it.

## Lead angle
Let such a snapshot script run on all systems during each load test, started and stopped with the test. Then the question "what did the machine do at 14:32?" has an answer, without repeating a three-hour run.
