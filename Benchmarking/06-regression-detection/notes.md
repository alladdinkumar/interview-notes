---
title: Detecting performance regressions
priority: 1
jd: Benchmarking and profiling, CI/CD, Quality metrics / release gates
---
## Keywords to say
baseline · threshold above the noise · gate or trend · change point · same machine, A and B together · false alarms destroy trust · instructions rather than time · `git bisect` with a script · owner and deadline for each regression · budget

## 30-second answer
I check performance on **two levels**. In the pull request: a few short benchmarks, old and new version alternately **on the same machine**, and a failure only for a clear difference, for example more than 10 per cent and outside the noise. Each night: the large set on fixed hardware, stored as a time series, with **change point detection**, so that slow creeping of 1 per cent per week is seen too. For a finding the tool names the range of commits, `git bisect` finds the commit, and a profile shows the cause. The most important quality of such a system is **few false alarms**.

## Learn
### A gate for the pull request
{{code: gate.py#gate}}

### A change point in the history
{{code: gate.py#change}}

### Find the commit automatically
```sh
git bisect start BAD GOOD
git bisect run ./check_speed.sh     # exit 0 = good, 1 = bad, 125 = cannot be built, skip
```
With noise, one measurement is not enough for a decision. The script must repeat until the result is clear, since **one** wrong answer sends the search in the wrong direction.

### Choose what to measure
| Metric | Noise | Good for |
|---|---|---|
| Time | high | what the user feels |
| CPU instructions (`perf stat`, Cachegrind) | very low, below 1 % | gates on shared machines |
| Allocations, number of queries | none | gates, easy to explain |
| Size of the package | none | web pages, apps |

## Interview questions
### How do you put performance tests in a CI pipeline?
Small and stable per pull request, larger at night, complete load test before the release. Each level has its own limits. Results are stored with commit, machine and version.

### Shared runners in the cloud are noisy. What do you do?
Compare old and new in the **same job**, alternately. Use counted metrics such as instructions, allocations, queries. Or a dedicated machine for the few that need real time.

### Fixed limit or comparison with the baseline?
Both. The limit protects the promise to the user: p95 below 500 ms. The comparison finds deterioration long before the limit is reached.

### How do you choose the threshold?
From the noise: run the same version 20 to 30 times and look at the spread. The threshold must lie well above it. If this is too coarse, reduce the noise and do not lower the threshold.

### Small losses add up. How do you find them?
A gate of 5 per cent never sees 1 per cent per week. So compare also with a fixed point, such as the last release, and look at the trend.

### A regression is reported. What next?
1. Repeat it. 2. Is the machine or the data different? 3. Narrow down the commits. 4. Compare profiles. 5. Fix, revert, or **accept with a reason** and set a new baseline. Every decision is recorded.

### When is a slowdown acceptable?
If it buys something more important, such as a security fix or correctness, and the budget still holds. Decided by the product owner, with numbers, and not silently.

### How do you bisect with a noisy benchmark?
Repeat each step until the interval is clear of the threshold, or use a metric without noise such as instructions. Check the two ends first: are good and bad really good and bad?

### What is change point detection?
A method that finds in a time series where the level changes permanently. An outlier is ignored, a step is reported with its position. It works better than a fixed percentage from run to run.

### Who is responsible for performance?
The team that makes the change. The performance group supplies tools, machines and help with the analysis. Otherwise it becomes the bottleneck.

## Traps
- Automatically taking the latest run as the baseline: slow loss becomes invisible.
- 200 benchmarks with 5 per cent false alarms each: ten alarms every night.
- Results without a record of the machine.

## Lead angle
Report the quality of the detection itself: how many alarms, how many of them real, how long from commit to finding. If fewer than about 80 per cent are real, developers stop looking, and then the system is worthless regardless of its technology.
