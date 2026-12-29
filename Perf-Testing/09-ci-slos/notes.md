---
title: Performance in CI, SLOs and regression detection
priority: 1
jd: CI/CD, Performance / load testing, Quality metrics / release gates
---
## Keywords to say
performance budget · baseline comparison · threshold · noise · SLI, SLO and SLA · error budget · burn rate · dedicated runner · trend · canary analysis · statistical significance

## 30-second answer
I run performance checks in **layers**: micro-benchmarks for hot code, a two-minute API load test on each merge, a longer test nightly, and the full-scale test before release. The gate compares with a **baseline** on the same hardware, using the median of several runs, because a single run is noise. In production the same targets live on as **SLOs** with error budgets.

## Learn
### What runs where
| Stage | Test | Time | Gate |
|---|---|---|---|
| Pull request | Micro-benchmarks, query count | 1–2 min | Over 10% slower, or more queries |
| Merge | API load, small and steady | 2–5 min | p95 over 15% worse than baseline |
| Nightly | Realistic mix, 30–60 min | 1 h | Trend and absolute targets |
| Weekly | Soak | 8 h or more | Memory and latency slope |
| Before release | Full peak, spike, failover | Hours | Release gate |
| Production | Canary, synthetic checks | Always | SLO burn rate, automatic rollback |

### SLI, SLO, SLA
- **SLI**: what you measure, for example the share of requests under 300 ms.
- **SLO**: the target you set yourself: 99.9% over 30 days.
- **SLA**: the promise to a customer with a penalty, looser than the SLO.

**Error budget** at 99.9% is 0.1%: in 30 days, 43.2 minutes, or 1,000 of each million requests.
**Burn rate** = observed error rate ÷ allowed error rate. At burn rate 14.4, 2% of a 30-day budget is gone in one hour, which is a common level for waking someone.

### A gate that survives noise
{{code: gate.py#gate}}

Why it works: the **median** ignores one bad run, the limit is the larger of a percentage and the **noise actually seen**, and "no decision" is allowed when the runs disagree too much.

## Interview questions
### How do you integrate performance testing into CI/CD?
Describe the layers in the table. Then the three hard parts: a stable environment (dedicated runner or container with fixed CPU), a baseline that is updated on purpose, and an owner who looks at failures. I start in report-only mode for two weeks to learn the noise, then switch the gate on.

### The performance gate fails randomly. What do you do?
It is a flaky test, with noise as the cause. Measure the variation with ten runs of the same build. Reduce it: dedicated machine, warm-up, fixed data, longer runs. Set the limit above what remains, use medians, and rerun automatically once before failing. If noise is 12%, a 5% limit makes no sense.

### SLI, SLO and SLA: what are the differences?
Indicator, objective, agreement. The indicator is a measurement, the objective is our internal target, the agreement is a contract with consequences. The SLO is tighter than the SLA, so we react before the customer has a claim.

### How do you choose an SLO?
Start from user experience and today's performance, not from a wish. If we deliver 99.95% now, 99.9% is a sensible first objective. 100% is wrong: it forbids change and costs without limit. I take few SLOs, on key journeys, and review each quarter.

### Absolute limits or comparison with a baseline?
Both. The absolute limit protects users. The comparison catches slow decay: five releases, each 5% slower, add up to 28% while every one of them passes the absolute limit.

### How do you find which commit made it slower?
Automate a bisect: build the middle commit, run the benchmark several times, compare with the limit. 100 commits need about 7 steps. If results per commit are stored, a change-point algorithm marks the place without any bisect.

### Does every pull request need a performance test?
No. Run the cheap checks always, and the load test when relevant paths change, or by label. Everything else is caught on merge or in the night, when only a few commits are in question.

### What is canary analysis?
The new version receives a small share of traffic beside the old one, and their metrics are compared for the same period. Because both see the same conditions, small differences become visible. If error rate or latency is clearly worse, traffic goes back automatically.

### How do you keep a baseline honest?
Store it with commit, environment and date. Update it only by a reviewed decision, for example after an accepted slowdown. If it simply follows the last run, it drifts and hides slow decay.

## Traps
- Gating on a single run.
- Shared CI runners for absolute numbers.
- An SLO that nobody acts on when it is missed.
- Full-scale load tests on each commit: slow, costly and ignored.

## Lead angle
Sell the gate with one prevented incident: "The merge check caught a query without an index at 40 rows. In production it would have scanned 60 million." One such story keeps the budget for the environment.
