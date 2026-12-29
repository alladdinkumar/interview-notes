---
title: Agile, estimation and release planning
priority: 2
jd: Agile / Scrum
---
## Keywords to say
definition of ready · definition of done · in-sprint automation · refinement · velocity · three-point estimate · risk buffer · release train · regression window · work in progress

## 30-second answer
In agile, testing is part of the story and not a phase after it. I am involved from refinement, where I ask for examples and risks, to production, where I watch the release. Automation is written **in the same sprint** and is part of done. I estimate testing with the team from risk and unknowns, give a range and not a single number, and say what would change it.

## Learn
### Where QA adds value in each ceremony
| Event | What a lead does |
|---|---|
| Refinement | Edge cases, testability, data needs, non-functional limits |
| Planning | Test effort included in the story, dependencies visible |
| Daily | What is blocked, what is ready to test early |
| Review | Shows quality: performance trend, coverage of risk |
| Retrospective | Brings one escaped defect and one process change |

### Ready and done
**Ready:** acceptance criteria with examples, dependencies known, test data possible, performance expectation stated.
**Done:** code reviewed, unit and API tests in CI, exploratory session completed, no critical defects, monitoring added, documentation updated.

### Three-point estimate
*Expected = (optimistic + 4 × likely + pessimistic) ÷ 6*, and *spread = (pessimistic − optimistic) ÷ 6*.

| Work | Best | Likely | Worst | Expected |
|---|---:|---:|---:|---:|
| Test design and review | 1 | 2 | 3 | 2.0 |
| Data and environment | 1 | 2 | 6 | 2.5 |
| API automation | 3 | 4 | 8 | 4.5 |
| Exploratory and fixes | 2 | 3 | 7 | 3.5 |
| **Total days** | | | | **12.5** |

Say "about 12 to 15 days, and the environment is the biggest uncertainty".

### What people forget to estimate
Environment set-up, test data, defect fixing and retesting, reviews, performance runs and their analysis, regression, documentation, holidays, and waiting for others.

## Interview questions
### How do you estimate testing effort?
Break the work down, estimate each part in three points with the people who will do it, compare with a similar past feature, and add the forgotten items. I give a range with assumptions, and re-estimate once the first unknown is resolved. If the date is fixed, I turn the question round: what scope of testing fits, and what risk does that leave?

### How do you complete automation in the same sprint?
Work on the API contract first, so tests are written while the feature is being built. Keep UI tests few. Slice stories small. Pair developers and QA. If automation regularly slips, the stories are too large or the framework is too hard to use.

### Testing always gets squeezed at the end of the sprint. What do you do?
Show the pattern with data: when stories reach testing. Then limit work in progress, slice stories so something is testable by day three, and let developers test each other's work. It is a flow problem, so asking testers to work faster does not solve it.

### What is the difference between definition of done and acceptance criteria?
Acceptance criteria belong to one story and describe its behaviour. The definition of done applies to every story and describes quality: reviewed, tested, monitored.

### How do you run regression in a two-week sprint?
Continuously. API regression on every merge, UI journeys nightly, and performance comparison nightly. Before release there is only a short confirmation and an exploratory session on the changes. A regression **week** means the automation is not doing its job.

### Scrum or Kanban for a QA team?
Kanban suits a platform or performance team with unplanned requests, because it limits work in progress and measures flow. Scrum suits feature teams with planned goals. The best structure is usually to have QA inside the feature teams, with a small platform group for shared tools.

### A deadline cannot move and testing is behind. What do you do?
Re-plan by risk on the same day. List what is not tested, rank by impact, and offer choices: reduce scope, release behind a flag to a small group, add people for clear tasks, or accept named risks. I make it visible early. A surprise on the last day is the real failure.

### How do you handle a story with no acceptance criteria?
It is not ready, but I do not simply refuse it. I propose three examples in the refinement and ask product to correct them. That takes five minutes, and people correct a wrong example faster than they write a right one.

### How do you plan testing across several teams for one release?
One shared risk list, an owner for each cross-team journey, contracts agreed early, a common integration environment with a schedule, a freeze date for interfaces, and a short daily check in the last week. Performance testing needs its own slot, because it needs a stable build and an environment to itself.

## Traps
- Giving a single number at once, under pressure.
- Treating QA as a mini-waterfall inside the sprint.
- Estimating only execution, not analysis and fixes.
- Accepting "we will automate it next sprint" again and again.

## Lead angle
Reserve performance work in the plan explicitly: baseline in the first sprint, a comparison in each following one, full scale two weeks before release so there is time to **fix** what it finds. A load test in the last week can only deliver bad news.
