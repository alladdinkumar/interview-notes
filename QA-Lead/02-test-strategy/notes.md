---
title: Test strategy and test plan
priority: 1
jd: Test strategy / planning
---
## Keywords to say
risk-based testing · scope and out of scope · test levels · entry and exit criteria · quality gates · test pyramid · non-functional requirements · traceability · living document · release recommendation

## 30-second answer
A **test strategy** is the long-lived answer to "how do we get confidence in this product": risks, test levels, automation approach, environments, data, tooling, gates and metrics. A **test plan** applies it to one release: scope, people, dates, entry and exit criteria. I start from risk, not from tools: what can fail, how likely, how bad, and what is the cheapest test that would tell us.

## Learn
### Strategy or plan
| | Test strategy | Test plan |
|---|---|---|
| Answers | How we test, and why | What we test now, who, when |
| Lifetime | The product | One release or project |
| Owner | QA lead or architect | Test lead for that release |
| Changes | Rarely | Often |

### Build a strategy from scratch in eight steps
1. **Understand** the product, users, architecture, past incidents and compliance needs.
2. **List risks**, scored by likelihood and impact. Involve developers, product and support.
3. **Set quality goals** that can be measured, such as "p95 under 400 ms at peak" or "no critical defect escapes".
4. **Choose test levels** for each risk: unit, component, contract, API, UI, performance, security, exploratory.
5. **Decide automation**: what, at which level, by whom, in which language.
6. **Plan environments and data**: how they are created, owned and reset.
7. **Define gates**: what blocks a merge, a deployment and a release.
8. **Measure and review** every quarter, using escaped defects to correct the strategy.

### A risk table you can draw in the interview
| Risk | Likelihood | Impact | Test response |
|---|---|---|---|
| Payment charged twice | Medium | Very high | Idempotency API tests, fault injection, reconciliation check |
| Search slow at peak | High | High | Load test at 1.5 times peak, p95 gate |
| Wrong help text | Medium | Low | Spot check, no automation |

### Entry and exit criteria
**Entry:** the build deploys, smoke passes, the environment and data are ready, acceptance criteria are agreed.
**Exit:** planned risk coverage is complete, no open critical or high defects without a signed decision, automated suites green, performance within budget, known issues documented.

### What to automate and what not to
Automate when it runs often, has a clear expected result, is stable, and is risky or slow by hand. Keep manual: new features still changing daily, look and feel, one-off checks, and exploration. A simple score is *(times run × minutes saved) against (build + maintenance)*.

## Interview questions
### Create a test strategy for a new product from scratch.
Clarify first: users, scale, architecture, release rhythm, compliance. Then walk the eight steps, spending most time on **risks** and **gates**. Finish with a rollout: first month, smoke tests and CI; second, API coverage of the top five risks; third, performance baseline and a UI journey for each critical path. Close with how you will know it works: escaped defects and lead time.

### What is the difference between a test plan and a test strategy?
The strategy is the approach and lasts as long as the product. The plan is the schedule and scope for one release and is thrown away afterwards. If I had to keep one, I would keep the strategy, because plans can be written in a day when the strategy is clear.

### What goes into a test plan?
Scope and out of scope, features and risks, test levels and types, environments and data, people and responsibilities, schedule, entry and exit criteria, deliverables, and risks to the plan itself with a mitigation. I keep it to two pages so it is read.

### How do you decide what to automate?
By value, not by count. Frequency, risk, stability, and how clearly the result can be judged. I push each check to the lowest level that can catch the problem, so a pricing rule is a unit test and only the purchase journey is a UI test. I also decide what to **delete**, because every automated test has a running cost.

### What should not be automated?
Usability and visual judgement, features that change every day, tests run once, checks where the set-up is worth more than the risk, and exploratory testing. CAPTCHA and one-time passwords are bypassed through a test hook, never automated through the UI.

### You have one day to test a feature. What do you test first?
Ask what would hurt most if it broke. Then: the main success path, money and data integrity, security and permissions, integrations that changed, then the most common error cases. I tell stakeholders in writing what was **not** tested and the risk that leaves.

### Requirements are missing or keep changing. What do you do?
I write down my assumptions as examples and get them confirmed quickly: "Given this, when that, we expect this". That exposes gaps faster than asking for a document. For frequent change I test at the API level, which is more stable than the UI, keep cases small, and agree a point after which changes move to the next release.

### How would you test a move from a monolith to microservices?
The new risks are at the boundaries. I would keep a set of end-to-end characterisation tests from the monolith as the safety net, add **contract tests** for each new service, compare old and new responses with **shadow traffic**, test failure between services with timeouts and retries, and baseline latency, because in-process calls become network calls.

### How do you balance speed and thoroughness?
By layering. On each commit, fast tests in under ten minutes. On merge, the API and integration suite. Nightly, the slow and wide tests. In production, canaries and monitoring for what cannot be proved earlier. Thoroughness moves, it is not removed.

### When do you stop testing?
When the exit criteria are met, or when the remaining risk is lower than the cost of delay and the business accepts it. New defects found per day falling towards zero, on a stable build, is a useful signal. It is a decision about risk, never "we ran out of test cases".

### How do you decide which tools to use?
Requirements first: application type, team language, CI, protocol support, licence, community. Then a one-week trial on our hardest scenario, scored against the same list. I prefer the language developers use, because then they contribute.

### Your suite is 95% automated but production defects are rising. What is wrong?
The number measures activity, not protection. Likely causes: tests assert little, coverage sits in low-risk areas, everything is mocked so integration breaks, or defects come from areas without tests such as configuration, data or load. I would map the last 20 escaped defects to "which level should have caught this" and fix the largest group.

## Traps
- Starting with tools ("we use Selenium") instead of risk.
- Promising 100% coverage. Say what you will leave out and why.
- Forgetting non-functional testing, data and environments.
- Making QA the approver who blocks. A lead gives a recommendation with evidence.

## Lead angle
Bring performance into the strategy without being asked: every critical journey gets a latency and error budget, a baseline, and a gate. Say "I treat performance as a requirement with a number, tested on every merge at small scale and before release at full scale."
