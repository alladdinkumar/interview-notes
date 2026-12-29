---
title: CPU profiling and flame graphs
priority: 1
jd: Benchmarking and profiling, Performance / load testing, Linux / Unix
---
## Keywords to say
sampling or instrumentation · on-CPU, off-CPU · `perf record -g` · flame graph: width = time, height = stack, colour means nothing · self and total time · frame pointers, symbols · IPC · top-down: front end, back end, bad speculation · differential flame graph · low overhead in production

## 30-second answer
A **sampling** profiler looks at the stack, for example 99 times per second, and counts what it sees. That has little overhead and works in production. I show the result as a **flame graph**: each box is a function, its **width** is the share of time, and callers are below. I look for wide boxes at the top, because that is where the CPU really works. If a request is slow but the CPU is idle, an on-CPU profile shows nothing: then I need **off-CPU** analysis, that is, waiting for locks, disk or network.

## Learn
### Read a flame graph
{{diagram: flame}}

`parse_json` has the widest free top edge: 45 per cent of the time is spent in the function itself. `handle_request` is wide too, but only because it calls others.

### A sampling profiler in 25 lines
{{code: sampler.py#sampler}}

The lines `a;b;c 57` are the *folded* format, from which the usual flame graph tools draw the picture.

### Tools
| Language or system | Tool |
|---|---|
| Linux, native code | `perf record -F 99 -g -p PID`, then `perf report` or a flame graph |
| Go | `pprof` |
| Java | async-profiler, Java Flight Recorder |
| Python | `py-spy`, `cProfile` (instrumentation), and the sampling profiler of Python 3.15 |
| Windows | Windows Performance Recorder and Analyzer (ETW), Visual Studio |
| Always on | Pyroscope, Parca, cloud profilers |

## Interview questions
### A process uses 100 per cent CPU. What do you do?
`top -H -p PID`: which thread? Then `perf top -p PID` or a 30-second profile, flame graph, widest top. Compare with a profile from good times. Save the evidence **before** restarting.

### Sampling or instrumentation?
Sampling: regular snapshots, low overhead, short functions can be missed. Instrumentation: measures every call, exact counts, but it slows down and distorts, especially with many small calls.

### What does the horizontal axis of a flame graph mean?
Not time order. The stacks are sorted by name, so that equal ones merge. Only the width counts. A graph over time is a *flame chart*.

### What is off-CPU analysis?
Where threads **wait**: locks, disk, network, sleeping. Trace the scheduler with eBPF (`offcputime`), or take several thread dumps. Slow response with low CPU always points to it.

### The stack shows `[unknown]`. Why?
Missing symbols or frame pointers. Build with `-fno-omit-frame-pointer`, install debug symbols, or use `--call-graph dwarf`. For JIT languages a map file is needed.

### Why 99 Hz and not 100?
To avoid running in step with a timer in the program that also fires each 10 ms. Otherwise you always see the same function or never.

### What is IPC, and what does it tell you?
Instructions per cycle, from `perf stat`. Low, for example 0.4: the CPU waits, mostly for memory. High, for example 2.5: it is really calculating, so reduce the work or use vector instructions. "CPU 100 per cent" can mean either.

### What is top-down analysis?
It divides the CPU's slots into useful work, wrong speculation, front end (instructions arrive too slowly) and back end (memory or execution units). It leads in a few steps to the cause. `perf stat --topdown` or VTune.

### How do you profile in production?
Sampling with a low rate, short periods, on one instance, tested before. Better still: continuous profiling, so that the profile from **before** the problem exists.

### How do you compare two versions?
Differential flame graph: red became wider, blue narrower. Same load, same duration.

## Traps
- Optimising the function that you suspect, without a profile.
- A profile of the debug build.
- A profile of the load generator rather than of the server. (It happens.)

## Lead angle
A performance report without a cause is half a report. "Version 2.4 is 12 per cent slower" starts a discussion. "12 per cent slower, because the new validation parses the JSON twice, see profile" ends it.
