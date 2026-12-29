---
title: Pipeline and instruction execution
priority: 2
jd: Computer architecture / hardware
---
## Keywords to say
fetch, decode, execute, memory, write back · throughput, not latency · hazards: structural, data, control · forwarding, stall · superscalar, out of order, reorder buffer · CPI, IPC · time = instructions × CPI × cycle time · SIMD · hyper-threading · Amdahl

## 30-second answer
A pipeline works like an assembly line: while one instruction is being executed, the next is decoded and a third is fetched. So **each** instruction takes just as long, but one is finished per cycle. Three kinds of **hazard** disturb this: a missing unit, data that is not ready yet, and a jump whose direction is unknown. **Forwarding** passes results on directly, and for the rest there are stalls. Modern cores are **superscalar and out of order**: they start several instructions per cycle, in the order in which data are ready, and finish them in the order of the program.

## Learn
### The basic formula
**Time = number of instructions × cycles per instruction × time per cycle.** Compiler and algorithm change the first, architecture and caches the second, the clock the third.

### Count the cycles
{{code: pipeline.py#pipeline}}

{{code: pipeline.py#examples}}

### Hazards
| Kind | Example | Remedy |
|---|---|---|
| Structural | two instructions need the same unit | more units |
| Data | result is used at once | forwarding, other order |
| Control | jump | prediction |

## Interview questions
### Explain the five classic stages.
Fetch the instruction, decode it and read registers, execute, access memory, write the result. Real processors have 10 to 20 stages.

### Does a pipeline make a single instruction faster?
No. It raises throughput. Latency can even grow a little because of the registers between stages.

### Why not 50 stages?
Shorter stages permit a higher clock, but a wrong prediction then throws away more work, and power use rises.

### What is a load-use hazard?
A value is loaded from memory and needed in the very next instruction. Even with forwarding one cycle is lost. Compilers place another instruction in between.

### What does out of order mean, and how does the result stay correct?
Instructions start when their inputs are ready. The **reorder buffer** makes results visible in program order, so interrupts and errors look right from the outside.

### What is register renaming?
More physical registers than visible ones. So two independent uses of the same register name do not wait for each other.

### What is the difference between IPC and clock rate?
Clock: cycles per second. IPC: work per cycle. 3 GHz with IPC 2 is faster than 4 GHz with IPC 1.

### What is hyper-threading?
Two sets of registers share the units of one core. If one thread waits for memory, the other uses the units. Gain typically up to 30 per cent, not 100. For benchmarks: state whether it is on.

### What is SIMD?
One instruction works on several values at once, for example 8 numbers of 32 bits with AVX2. Suitable for pictures, video, AI, checksums. The compiler often does it by itself with `-O3`.

### What does Amdahl's law say?
The part that cannot run in parallel limits the gain. With 95 per cent parallel, never more than a factor of 20, no matter how many cores.

### RISC or CISC?
RISC: simple instructions of equal length, memory only by load and store (ARM, RISC-V). CISC: complex instructions of variable length (x86), which are divided internally into simple micro-operations.

### What are Spectre and Meltdown?
Attacks that use traces which **speculatively** executed instructions leave in the cache. Protection costs performance, mostly with many system calls. When comparing machines, check whether the protection is equally switched on.

## Traps
- Comparing processors by clock rate.
- MIPS as a measure between different architectures.
- "Out of order" does not mean that your program can see a changed order within one thread.

## Lead angle
Use the formula to explain a benchmark result: did the number of instructions change (software), or the cycles per instruction (cache, prediction), or the clock (power, heat)? Three counters answer that.
