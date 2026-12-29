---
title: Performance testing fundamentals
priority: 1
jd: Performance / load testing
---
## Keywords to say
load · stress · soak · spike · scalability · baseline · benchmark · non-functional requirement · throughput · latency · percentile · saturation · bottleneck · service level objective · entry and exit criteria

## 30-second answer
Performance testing answers three questions with numbers: is it **fast enough**, does it **stay** fast at the expected load, and **where does it break** first. I begin with requirements, such as "p95 under 300 ms at 500 orders a second with under 0.1% errors". Then I model realistic traffic, run on a controlled environment while watching the servers, find the bottleneck, and retest after one change. The deliverable is a decision, not a graph.

## Learn
### Types of test
| Type | Load | Question | Typical find |
|---|---|---|---|
| Smoke | 1–5 users, a minute | Does the script work? | Broken correlation |
| Load | Expected peak, 30–60 min | Do we meet the target? | Slow queries |
| Stress | Beyond peak until it breaks | Where, and how, does it fail? | Pool limits, bad failure mode |
| Spike | Sudden jump | Do we survive and **recover**? | Slow autoscaling, retry storm |
| Soak | 70–80% of peak, 8–72 h | Does it degrade with time? | Leaks, full disks, log growth |
| Scalability | Steps with more resources | Does adding servers help? | Shared database, locks |
| Volume | Normal load, large data | Does data size hurt? | Missing index |
| Breakpoint | Slow continuous ramp | What is the maximum? | Capacity number |

### The process
{{diagram: process}}

### Requirements: turn words into numbers
"It must be fast" becomes: **which action**, **how fast at which percentile**, **at what load**, **with which data**, **with what error rate**, **on which environment**.
> *Placing an order: p95 ≤ 300 ms and p99 ≤ 800 ms, at 500 orders a second, with 50 million existing orders, errors ≤ 0.1%.*

If nobody has a number, take it from today's production (analytics, access logs), the business peak plus growth, and what users tolerate. A useful guide: 0.1 s feels instant, 1 s keeps the flow of thought, 10 s loses attention.

### Baseline and benchmark
A **baseline** is your own earlier result, used to see change. A **benchmark** is an agreed standard or a comparison with others under the same rules. You compare each build with the baseline.

### Entry and exit criteria
**Entry:** functionally stable build, environment sized and alone, production-like data, monitoring in place, targets agreed, script checked with one user.
**Exit:** targets met in three consistent runs, or misses explained and accepted, no unexplained errors, soak finished without growth in memory or latency, report reviewed.

## Interview questions
### What are load, stress, soak and spike testing?
Load checks the expected peak. Stress goes past it to find the limit and the way it fails. Soak holds a realistic load for hours to find leaks and slow growth. Spike jumps suddenly to test reaction and recovery. Give one defect each finds, because that shows experience.

### Performance testing versus performance engineering?
Testing measures a finished system and reports. Engineering works through the whole life: requirements, design review, profiling, budgets in CI, tuning, production monitoring. I am hired to test, but the value comes from engineering.

### How is performance testing different from functional testing?
Functional testing asks whether the result is right, usually with one user and a yes or no. Performance testing asks how well, with many users, and the answer is a distribution that must be interpreted. It needs a production-like environment and data, and monitoring of the inside.

### How do you gather non-functional requirements when nobody has them?
Propose and let them correct. From logs I take the busiest hour, the mix of actions and today's p95. I add expected growth and a safety margin. Then I ask: "is losing 1 in 1,000 orders at peak acceptable?" People answer concrete questions.

### Describe the performance testing life cycle.
Requirements, workload model, environment and data, scripting, a baseline run, the planned tests with monitoring, analysis, tuning with one change at a time, retest, report. In a mature team this runs in small form on every merge.

### When do you start performance testing?
As soon as one API works. A two-minute check on each merge catches a new query in a loop on the day it is written. The full-scale test before release should confirm, not discover.

### What does a performance test plan contain?
Goals and targets, scope and what is left out, workload model with its source, environment and how it differs from production, data, tools, monitoring, schedule and people, entry and exit criteria, risks, and how results will be reported.

### Why is a two-minute test weak evidence?
Caches, connection pools, just-in-time compilation and autoscaling are still settling. Garbage collection and scheduled jobs may not have happened yet. A p99 needs thousands of samples. Two minutes is fine for spotting a regression, but not for stating capacity.

### Would you run a load test in production?
Yes, with controls: agreement, a low-traffic window, traffic that can be recognised and excluded from reports, test accounts, payments stubbed, a gradual ramp, an automatic stop on error rate, and the on-call team informed. It gives the only fully realistic answer. I never run a spike there without a tested stop.

### On-premises or cloud load generators?
Cloud gives many regions, high volume and pay per use. On-premises suits internal systems and strict data rules, with lower network noise. For public systems I generate from outside to include the real network. For comparing builds I stay close to the servers, to reduce noise.

### How do you make sure results are trustworthy?
Check the generator is not the limit, the environment is alone, the data is varied, errors are examined and the achieved load equals the planned load. Repeat at least three times. If runs differ by more than about 5 to 10%, I fix the noise before drawing conclusions.

## Traps
- Quoting only averages.
- Reporting "supports 1,000 users" with no rate, think time or mix.
- Starting with a tool. Start with the question.
- Changing three things between runs.

## Lead angle
Tie the target to money or users before testing: "at sale peak we take 500 orders a second, and each second of outage is 500 lost orders". It decides how much testing is worth, and gives you support when the result is bad news.
