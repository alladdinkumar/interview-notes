---
title: Quality metrics and release gates
priority: 1
jd: Quality metrics / release gates
---
## Keywords to say
escaped defects · defect leakage · lead time · change failure rate · mean time to restore · flake rate · quality gate · release readiness · trend over snapshot · leading and lagging indicators · error budget

## 30-second answer
I choose a few metrics that lead to a decision: **escaped defects** (are we protecting users), **time to feedback** (are we fast), **flake rate** (can we trust the suite), and **change failure rate** (do releases hurt). I look at trends, never at one number, and never use a metric to judge a person, because then people optimise the number. For release I use a gate with agreed thresholds, and give a recommendation with the remaining risk.

## Learn
### Metrics worth having
| Metric | Formula | Good question it answers |
|---|---|---|
| Defect leakage | Found in production ÷ all found | Are our tests looking in the right places? |
| Defect removal efficiency | Found before release ÷ all found | Same, seen positively. 95% and above is strong |
| Change failure rate | Deployments causing an incident ÷ all | Are releases safe? |
| Time to restore | Median time from incident to recovery | Can we recover? |
| Lead time | Commit to production | Is testing the bottleneck? |
| Flake rate | Runs that failed then passed unchanged ÷ all | Do people trust a red build? |
| Mean time to detect | Fault introduced to fault noticed | Is monitoring working? |
| Performance budget | p95 now against the baseline | Are we getting slower? |

**Worked example:** 95 defects found in testing and 5 by users in the next 30 days. Leakage is 5 ÷ 100 = 5%. Removal efficiency is 95%.

### Metrics that mislead
| Metric | How it goes wrong |
|---|---|
| Number of test cases | Rewards copies |
| Automation percentage | Counts easy tests, hides risk |
| Code coverage | A line can run without being checked |
| Defects per tester | People file trivia, and stop helping each other |
| Pass rate alone | 98% passing is bad if the 2% is payment |

### A release gate you can defend
| Gate | Threshold | If it fails |
|---|---|---|
| Critical journeys | 100% pass | Stop |
| Open critical or high defects | 0, or a signed exception | Stop or sign |
| API and contract suites | 100%, quarantined tests listed | Investigate |
| p95 latency and error rate at peak load | Within budget, no worse than 10% over the last release | Stop |
| Security scan | No new critical findings | Stop |
| Rollback tested | Yes | Stop |
| Monitoring and alerts in place | Yes | Delay |

Automate each line, so the gate is a report and not a meeting.

### Return on investment of automation
*Saved = (manual minutes − review minutes) × runs. Cost = build + maintenance + infrastructure.*
Example: a manual regression takes 40 hours and runs twice a month, so 960 hours a year. Automation costs 400 hours to build and 150 to maintain. The first year saves 410 hours, later years 810. Then add what money does not show: feedback in minutes, and releases that no longer wait.

## Interview questions
### Which QA metrics do you track?
Name four and the decision each one drives. "Escaped defects by level tells me where to invest. Pipeline time tells me when to split or move tests. Flake rate over 1% triggers a clean-up. p95 against baseline blocks a release." Then say which popular ones you avoid and why.

### How do you measure the effectiveness of testing?
By what gets past it. Leakage trend, plus the severity of what leaked, plus the time to detect it. I back that with a check of the tests themselves: mutation testing on critical modules shows whether tests fail when the code is wrong.

### How do you calculate automation ROI?
Give the formula and the worked example. Be honest about maintenance, usually 15 to 30% of the build effort a year, and say the bigger gain is frequency: a suite that ran twice a month now runs on every merge.

### Is the release ready? How do you decide?
I do not decide alone. I present the gate table: what passed, what did not, what was not tested, and my recommendation. If a gate fails, I give options: fix and delay by a day, release behind a flag, or release with a documented workaround. The business owner takes the risk decision, and it is recorded.

### Would you release with failing tests?
It depends on why. A known test problem, confirmed by hand, with a ticket: yes. A failure in a low-risk area with a workaround and a signature: possibly. An unexplained failure: no, because I cannot describe the risk I would be asking others to accept.

### What code coverage do you aim for?
I use it to find what is **not** tested, not as a target. A floor of about 70 to 80% on new code prevents neglect, critical modules deserve branch coverage near 100%, and I never chase the last few percent of trivial code.

### Management wants to see "number of test cases executed". What do you do?
I give it, next to the number that matters. Then I explain with an example: "We ran 4,000 tests, and the two customer problems came from areas with none." Usually the report changes within a month because the second number is more useful to them.

### How do you justify more QA people or budget?
With the cost of the current state. Hours lost to incidents, delayed releases, regression time per cycle. Then three options with cost and effect: hire, automate more, or accept a smaller scope. I recommend one. Asking with options works better than asking for a head.

### Design a system that collects test results from all teams.
Runners send results in one format, such as JUnit XML, to an API. A queue absorbs bursts, a worker parses and stores them: metadata in PostgreSQL, artefacts in object storage. On top: history per test, flake detection (same commit, different result), duration trends, ownership and alerts. Key decisions are a stable test identifier, retention, and idempotent uploads, because CI retries.

### What is an error budget?
If the target is 99.9% success, 0.1% is allowed to fail, about 43 minutes in 30 days. While budget remains, we release freely. When it is spent, work moves to reliability. It ends the argument between speed and stability by agreeing on the number first.

### What do you put on an executive dashboard?
Five lines, each with a trend and a colour: escaped critical defects, change failure rate, lead time, performance against budget, and the top risk in plain words. No test counts.

## Traps
- Presenting a metric with no decision attached.
- Using individual numbers to compare people.
- One snapshot with no baseline.
- Treating a gate as the QA team's veto, not an agreed rule.

## Lead angle
Put performance in the gate as a **comparison**, not only an absolute limit. "Within the SLO but 30% slower than last release" should stop and ask why, because three such releases later you are out of the SLO with no single cause to fix.
