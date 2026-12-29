---
title: Branch prediction and speculation
priority: 2
jd: Computer architecture / hardware, Benchmarking and profiling
---
## Keywords to say
guess the direction, execute ahead, throw away if wrong · 15 to 20 cycles lost · 2-bit counter, history, TAGE · branch target buffer · sorted data · branchless code, `cmov` · `[[likely]]` · misses per 1,000 instructions · side channel

## 30-second answer
At a branch the processor does not wait for the result but **guesses** and executes ahead. If it was right, no time is lost. If it was wrong, the work is thrown away, about **15 to 20 cycles**. Modern predictors look at the history of many branches and are right in well over 95 per cent. Only **random** data cannot be predicted: then sorting, a calculation without a branch, or another algorithm helps. I recognise the problem by the counter for branch misses per thousand instructions, not by looking at the code.

## Learn
### Two simple predictors
{{code: predictor.py#predictors}}

{{code: predictor.py#patterns}}

### Without a branch
```c
// with a branch: bad for random data
for (i = 0; i < n; i++) if (a[i] >= 128) sum += a[i];
// without: always the same work
for (i = 0; i < n; i++) sum += a[i] & -(a[i] >= 128);
```
Modern compilers often do this themselves, so check the generated code before you conclude anything from a benchmark.

## Interview questions
### Why is processing a sorted array faster?
With sorted data the condition is false for a long time and then true for a long time: two wrong guesses in total. With random data every second guess is wrong. If the compiler makes branchless code, the difference is gone.

### How does a 2-bit predictor work?
Four states from "surely not" to "surely yes". Only **two** wrong guesses in a row change the direction. So a loop costs one miss at its end and not two.

### What does the branch target buffer do?
It remembers **where** a jump leads, so that fetching can continue at once. Important for indirect jumps such as virtual functions.

### What does a wrong guess cost?
Length of the pipeline up to the decision, about 15 to 20 cycles. Example: 5 misses per 1,000 instructions × 17 cycles = 85 cycles more per 1,000 instructions.

### When is branchless code better, and when worse?
Better with random conditions and little work. Worse if the condition is easy to predict, or the work that is saved is expensive.

### Do `likely` and `unlikely` influence the predictor?
Hardly. They tell the **compiler** to put the usual path in a straight line, which helps the instruction cache.

### How do you measure it?
`perf stat -e branches,branch-misses`. More than about 1 per cent of the branches wrong is worth a look. `perf record -e branch-misses` shows the place.

### Why does the same benchmark become faster when repeated with the same data?
The predictor learns the pattern, up to several thousand elements. Therefore change the data in each round.

### What does speculation have to do with security?
Instructions thrown away leave traces in the cache. Spectre reads secrets through them. Countermeasures cost performance and must be named in comparisons.

## Traps
- Quoting the sorted-array example without checking that your compiler still shows it.
- Random numbers generated within the measured loop.
- Optimising branches when memory is the bottleneck.

## Lead angle
In reviews of benchmarks ask about the input data first. "Always the same ten records" is the most common reason why a laboratory result is never reached in production.
