---
title: Reporting results and leading performance work
priority: 1
jd: Leadership / mentoring, Performance / load testing
---
## Keywords to say
bottom line first · target against actual · evidence · business impact · recommendation · confidence and limits · trend · options · ownership · performance culture

## 30-second answer
A performance report starts with the **decision**: can we release, and at what risk? Then targets against results in one table, the main finding with evidence, the recommendation with cost, and the limits of the test. Graphs support the story, they are not the story. As a lead, I make performance everybody's work: targets in stories, a small gate in CI, and engineers who can run the tests themselves.

## Learn
### One-page report
```text
Bottom line   Not ready for the sale. Safe up to 320 orders/s, the target is 500.
Why           Orders wait for database connections (evidence: graph 1).
Impact        At 500/s about 1 in 8 customers would wait over 3 s.
Options       A. Move the tax call out of the transaction: 2 days, expected 600/s.
              B. Double the pool: 1 hour, expected 400/s, more load on the database.
Recommend     A, with B as a safety step today.
Limits        Test data is 60% of production size. Payment provider was simulated.
```
*The numbers are an example.*

### Target table
| Journey | Target p95 | Result p95 | Load | Errors | Verdict |
|---|---:|---:|---:|---:|---|
| Search | 400 ms | 310 ms | 900/s | 0.02% | Pass |
| Place order | 300 ms | 2,900 ms | 500/s | 1.4% | **Fail** |

### The same finding for three audiences
| Audience | Say |
|---|---|
| Executive | "The sale would lose about 12% of orders in the busiest hour. A two-day fix removes the risk." |
| Product | "Checkout is fine until 320 orders a second. Above that people wait more than 3 seconds." |
| Engineer | "Pool wait starts at 320/s. The connection is held for 15 ms during the tax call. Trace attached." |

### Leading the practice: first six months
1. Targets for the five most important journeys, agreed with product.
2. A trusted environment, or one that can be created on demand.
3. Baseline and dashboard, the same as production.
4. Gate in CI, in report-only mode first.
5. Every team has one person who can run and read a test.
6. Review: which production problems did we miss, and why?

## Interview questions
### How do you report results to non-technical stakeholders?
Start with the decision, use money and users, and show one graph at most. I translate "p95 of 3 s" into "1 in 20 customers waits over 3 seconds". I state the recommendation and what I need from them.

### What does a performance test report contain?
Bottom line, goals and targets, what was tested and how, environment and differences from production, results against targets, findings with evidence, recommendations with effort, limits, and an appendix with raw data so that others can check it.

### You find a severe bottleneck just before release.
Confirm it with a second run and check the generator. Measure who is affected and at what load. If expected traffic stays below the limit, release with a rate limit and monitoring. If not, options: fix, switch the feature off, or delay. I present it the same day, with evidence and a recommendation.

### Developers say the problem is your test, not their code. What do you do?
Take it as a fair question. Show the workload source, the generator's health and the achieved rate, and reproduce it with one simple request, away from the tool. Then look at the trace together. Usually the discussion ends when we both look at the same span.

### How do you prioritise performance issues with developers?
Impact × likelihood ÷ effort. I bring the evidence and expected gain, and they bring the effort. Two or three items per sprint, each with a measurable target, are better than a list of thirty.

### Tell me about a performance improvement you led.
Use: target and gap, how you found the cause, options and choice, before and after under the **same** load, and how it stays fixed. Mention who did the code change. Leading it is the credit you want.

### How do you prioritise performance testing with little time?
Test the one or two journeys that carry the money, at expected peak, against the last release. Skip soak and spike but say so. One good hour with monitoring is better than five kinds of tests with no analysis.

### How do you build a performance culture?
Make it visible and easy: dashboard everyone sees, targets in user stories, a two-minute test that developers can run, praise for improvements, and short reviews of production incidents. Rules come after habits.

### How do you decide when tuning is good enough?
When the target is met with headroom, three times in a row. After that, further tuning costs more than it brings. I write down the next bottleneck and its limit, so we know when to come back.

### What are the biggest challenges in performance testing?
Environments unlike production, unrealistic data, missing targets, late involvement, noise, and results nobody acts on. For each I can name what I did about it, and the last is solved by reporting decisions, not graphs.

## Traps
- A 40-page report with the conclusion on page 38.
- "Response time was good." Compared with what target, at what load?
- Hiding the limits of the test. Say them first, and you will be trusted.
- Blaming a team in a report.

## Lead angle
End each report with a named owner and a date for each action, and put last time's actions at the top of the next one. It shows whether performance work changes anything.
