---
title: Microbenchmarks
priority: 2
jd: Benchmarking and profiling, C / C++
---
## Keywords to say
dead code elimination · `DoNotOptimize` · constant folding · warm-up, JIT, branch predictor · timer resolution · batch · cache effects depend on data size · Google Benchmark, JMH, `timeit` · random input · relevant share of the whole (Amdahl)

## 30-second answer
A microbenchmark measures a small piece of code, and the compiler is the main opponent: if the result is not used, it removes the calculation and I measure **nothing**. So I use a proven tool: Google Benchmark for C++, JMH for Java, `timeit` or `pyperf` for Python. I keep results alive with `DoNotOptimize`, vary **size and input** because caches and branch prediction change everything, and check the generated code if a number looks too good. And I ask first which share the piece has in the whole: a function with 2 per cent of the time is not worth it.

## Learn
### A small harness in C++
{{code: bench.cpp#harness}}

### Same work, other order in memory
{{code: bench.cpp#order}}

The matrix is much larger than the cache. By rows, the next value is already in the loaded cache line. By columns, almost every access waits for memory.

### Amdahl's law
Speed-up = 1 / ((1 − p) + p / s), with share `p` and factor `s`.

| Share | Piece 10 times faster | Piece infinitely fast |
|---|---|---|
| 5 % | 1.05 | 1.05 |
| 50 % | 1.8 | 2 |
| 90 % | 5.3 | 10 |

## Interview questions
### Why can a loop measure as 0 ns?
The compiler saw that nobody uses the result and removed it, or calculated it at compile time. Use the result, hide the input from the compiler, look at the assembly.

### What does `DoNotOptimize` do?
It tells the compiler that a value is read and possibly changed by something unknown, usually with an empty assembler statement. So the value must be calculated. It costs nearly nothing.

### Why is the first call slower?
Cold caches, page faults for new memory, untrained branch prediction, lazy loading, JIT not yet compiled. Decide whether the warm or the cold case matters, and measure that one.

### Which clock do you use?
A **monotonic** one: `steady_clock`, `perf_counter`, `System.nanoTime`. The wall clock can jump. Below about 100 ns measure many repetitions together, because reading the clock costs around 20 to 50 ns.

### A sorted array is processed faster than an unsorted one. Why?
Branch prediction: with sorted data the `if` is easy to guess. If the compiler uses instructions without branches, the effect disappears. So check with counters: `branch-misses`.

### Why is a linked list slower than a vector for reading?
Both are O(n), but the nodes lie anywhere in memory: a possible cache miss per element. The vector is continuous and the hardware loads ahead.

### How do you benchmark Java?
JMH: it handles warm-up, separate processes (forks), and dead code (`Blackhole`). A loop with `nanoTime` in `main` measures mostly the JIT.

### How do you benchmark Python?
`python -m timeit` for one line, `pyperf` for reliable results with several processes. Collection is switched off during `timeit`.

### Micro is faster, but the application is not. Why?
Small share of the total (Amdahl), other bottleneck, the cache is shared with other code in reality, different input. That is why each micro result needs a check in the complete system.

## Traps
- `-O0` or an unrealistic compiler setting.
- Always the same input: the predictor learns it by heart.
- Memory allocation inside the measured part without intention.
- Comparing languages by a loop.

## Lead angle
Use microbenchmarks to **choose** between solutions and to protect a hot function in the pipeline. Never use them alone to promise something to a customer.
