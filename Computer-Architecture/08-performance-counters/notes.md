---
title: Performance counters
priority: 2
jd: Computer architecture / hardware, Benchmarking and profiling
---
## Keywords to say
PMU · `perf stat`, `perf record` · cycles, instructions, IPC · cache misses, branch misses per 1,000 instructions (MPKI) · top-down: retiring, bad speculation, front end, back end · multiplexing · bandwidth limit · frequency, turbo · hypothesis first, then the counter

## 30-second answer
Each processor has counters for events such as cycles, instructions and cache misses. I read them with **`perf stat`**. I begin with **IPC**: if it is low, the core is waiting. Then **top-down**: where do the slots go? Useful work, wrong speculation, front end or back end. In the back end I distinguish memory from calculating units. I always relate misses to **1,000 instructions**, as absolute numbers say nothing. So "it is slow" becomes "60 per cent of the slots wait for memory, because the working set no longer fits into the L3".

## Learn
### Read the output of perf automatically
`perf stat -x,` writes one line per event, separated by commas. This program calculates the ratios and gives a first opinion.

{{code: read_perf.py#read}}

{{code: read_perf.py#verdict}}

The limits are rules of thumb for a first direction, not laws.

### Top-down
| Area | Meaning | Next step |
|---|---|---|
| Retiring | useful work | better algorithm, vectors |
| Bad speculation | wrong guesses | branch misses, sorted data |
| Front end | instructions come too slowly | code size, layout, profile-guided optimisation |
| Back end: memory | waits for data | cache levels, bandwidth, NUMA |
| Back end: core | units are full | divisions, dependencies |

## Interview questions
### What does an IPC of 0.5 mean?
The core completes one instruction every two cycles, though 4 to 6 per cycle would be possible. It mostly waits, usually for memory. But a tight loop of waiting (spin) can show a **high** IPC without useful work.

### CPU use is 100 per cent. Is the CPU the bottleneck?
Not necessarily. The time in which a core waits for memory counts as busy too. IPC and top-down distinguish it. With a memory limit a higher clock hardly helps.

### What is MPKI?
Misses per 1,000 instructions. It makes programs of different length comparable. LLC MPKI above about 5 to 10 is usually worth a look.

### How do you recognise a limit of memory bandwidth?
Throughput does not rise with more threads, latency of memory rises, transfer reaches the value measured with STREAM. `perf stat -e` uncore counters, Intel PCM or `likwid`.

### What is multiplexing of counters?
There are only about 4 to 8 real ones per core. If you request more, perf takes turns and extrapolates, shown as a percentage behind the value. So few events per run.

### Counters are missing in the cloud or container. What to do?
Many virtual machines hide them. Alternatives: larger or bare-metal instances, software events, sampling with eBPF, or repeating the case on your own machine. For containers `perf_event_paranoid` and rights matter.

### How do counters help with regressions?
**Instructions** hardly vary, less than 1 per cent. So even small changes can be seen on noisy machines. Time then confirms on a quiet one.

### How do you influence nothing while measuring?
Counting is almost free. Sampling costs more with a higher rate. Always measure once with and once without the tool.

### Which counters do you look at first?
cycles, instructions, branch-misses, L1 and LLC misses, dTLB misses, context switches, migrations, page faults. `perf stat -d` gives most of them.

### What do Windows users take?
Windows Performance Recorder with PMU events, Intel VTune, AMD uProf.

## Traps
- Searching through 200 events until something stands out.
- Comparing events of different processors by name: they often count different things.
- Without a fixed frequency, time and cycles tell different stories.

## Lead angle
Put three values beside each benchmark result: instructions, IPC, frequency. With these, half of all "why is it slower today?" questions can be answered without a new run.
