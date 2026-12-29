---
title: Method and statistics
priority: 1
jd: Benchmarking and profiling, Performance / load testing
---
## Keywords to say
question first · hypothesis · one change at a time · warm-up · repeat runs, not only iterations · median and spread · coefficient of variation · confidence interval · A/A test · interleave A and B · noise floor · statistical and practical significance · reproducible: record the environment

## 30-second answer
A benchmark answers **one question**, so I write it down first, with the metric and what difference would matter. Then I control the environment: same machine, fixed CPU frequency, nothing else running, warm-up, and versions recorded. I run A and B **alternately, several times**, and compare **medians with a confidence interval**, not single numbers. First I do an **A/A test**: the same version against itself. It shows the noise, and any difference smaller than that means nothing. In the end I report the result with its limits, including what I did not measure.

## Learn
### Comparing two versions honestly
{{code: compare.py#compare}}

{{code: compare.py#use}}

### Steps
1. Question, metric, smallest difference that matters.
2. Workload that resembles the real one.
3. Prepare the machine, record everything.
4. A/A test: how large is the noise?
5. Runs in alternating order: A B B A A B.
6. Look at the raw data as a plot. Two groups of points are a finding, not a nuisance.
7. Compare with an interval, explain the cause with a profile.
8. Write down the limits.

### Quiet machine (Linux)
| Source of noise | What helps |
|---|---|
| CPU frequency and turbo | governor `performance`, turbo off for comparisons |
| Scheduler moves the process | `taskset -c 3` or `numactl` |
| Heat | pause between runs, watch the frequency |
| Page cache | warm on purpose, or empty it on purpose |
| Address layout, link order | several builds and process starts |
| Cloud neighbours | dedicated host, A and B on the same instance |

## Interview questions
### How do you design a benchmark?
Question, metric, realistic load, controlled environment, warm-up, repeated runs, statistics, explanation by profile, report. In this order. The most frequent mistake is to start with the tool.

### Mean, median or minimum?
**Median** as a robust standard. **Minimum** for small calculations with only additive noise. **Mean** if the total matters, such as cost. **Percentiles** for the latency of requests. Always add the spread.

### What is the coefficient of variation?
Standard deviation divided by the mean. Below about 2 per cent is good for CPU benchmarks. At 10 per cent you cannot prove a change of 3 per cent without a great many runs.

### How many runs are enough?
Until the confidence interval is smaller than the difference that matters. Start with 10 per version, look at the interval, then decide. Half the interval needs about four times the runs.

### What is an A/A test?
Compare a version with itself. If it shows a "difference", the setup is unsuitable or there is an effect of order. I do this before each important comparison.

### Two versions differ by 2 per cent. Is that real?
Depends on the noise. If the interval for the difference does not contain zero and is repeated on another day, it is probably real. The next question is whether 2 per cent matters for the user.

### What does statistically significant mean?
Such a difference would be rare if there were no real effect. It does **not** say that the effect is large or important. With many runs even 0.1 per cent becomes significant.

### Why alternate A and B?
The machine changes over time: temperature, neighbours, cache. If all A runs come first, this drift looks like a difference between versions.

### How do you average speed-ups across several programs?
**Geometric mean** of the ratios. The arithmetic mean of ratios depends on which version you use as the base. Show the individual values as well.

### What is steady state?
The part after warm-up where values no longer change systematically. JIT, caches, connection pools and autoscaling need time. Some programs never reach it, and then you should say so.

### Which benchmarks from the industry do you know?
SPEC CPU, SPECjbb, TPC-C and TPC-H for databases, STREAM for memory, fio for disks, iperf3 for networks, MLPerf for AI. They help to compare machines. For your own product your own load is better.

## Traps
- Best of A against average of B.
- Debug build, or logging switched on.
- Changing two things together.
- More decimals than the noise allows.

## Lead angle
Decide **before** the measurement which result leads to which action. Then nobody can discuss the number away afterwards. I also keep a page for each benchmark: question, set-up, raw data, conclusion, limits. Another person must be able to repeat it.
