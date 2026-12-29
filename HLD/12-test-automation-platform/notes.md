---
title: Test automation platform
priority: 1
jd: Automation framework design, CI/CD, Flaky tests / reliability of suites, Kubernetes
---
## Keywords to say
test selection · shards by duration · clean, short-lived runner · isolated data · artefacts: log, trace, video · result store with history · flaky detection, quarantine with owner and deadline · retry is information · feedback under 10 minutes · status back to the pull request

## 30-second answer
A commit triggers the platform. The **planner** chooses the affected tests and divides them into **shards of equal duration**, using times from earlier runs. Each shard runs in a **fresh container** with its own test data. If a runner dies, its shard is given to another. Results go to a **result store** with history, files such as traces and videos to an object store. From the history the platform recognises **unstable tests**, separates them and assigns them to an owner. The answer returns to the pull request in less than ten minutes.

## Learn
### Requirements and numbers
200 developers, 1,000 runs a day, 20,000 tests, one after another 40 hours. Goal 10 minutes: 40 × 60 / 10 = 240 shards at full run. With test selection an average of 10 per cent, so about 24. History for 90 days: 1,000 × 2,000 results = 2 million rows a day.

### Draw it
{{diagram: testplatform}}

1. **Pull request → planner.** "What has to run, and how do I divide it?"
2. **Queue.** "Urgent ones first, night runs last."
3. **Runners.** "Exist only for one shard."
4. **Test environment.** "Own data per run, browsers in the grid."
5. **Results and files.**
6. **Analysis.** "Same commit, different result: unstable."
7. **Back to the pull request.**

### The core in code
{{code: planner.py#shards}}

{{code: planner.py#select}}

{{code: planner.py#flaky}}

## Interview questions
### How do you divide 20,000 tests over runners?
By duration, longest first, each to the runner with the least work so far. By number would leave one runner with all the slow ones. Alternative: runners fetch small packages from a queue, which balances by itself.

### How do you choose the tests for a change?
By dependency: changed file → modules → tests, for example with the build system's graph or recorded coverage. Plus a small set that always runs, and the full run at night. Measure how often the night run finds something that selection missed.

### How do you deal with unstable tests?
Recognise: same commit, different results. Repeat once and **record** it, not hide it. Quarantine: runs, but does not block, with an owner and deadline (two weeks), after that repair or delete. Report the rate per team.

### How do you prevent tests from influencing each other?
Own data per run (prefix or own schema), no fixed names, parallel from the beginning, random order, fresh container.

### A runner disappears in the middle. What happens?
Lease with an expiry: if no sign of life comes, the shard goes back to the queue. Results are stored by run, test and attempt, so double execution does no harm.

### How do you keep it quick when many push at once?
Scale runners by queue length, cancel outdated runs of the same branch, warm images and caches, quota per team, priority for the release.

### What does a good failure report contain?
Step, expected and actual value, screenshot or trace, log of the service with the trace ID, history of this test, last change nearby, owner. Goal: understand it without running it again.

### Which measures do you show management?
Time until feedback at p90, share of runs that fail without a product error, errors found per level, escaped errors, cost per run.

### Build or buy?
Buy or use what is there for execution (GitHub Actions, browser clouds, ReportPortal, Allure). Build what is special: selection, data, connection with your product.

### How would you use AI here?
Group similar failures, suggest a probable cause, draft the ticket. A person decides about quarantine and deletion.

### How do you test the platform itself?
Suites with known results: always green, always red, unstable at 30 per cent, endless, one that kills its runner. Every platform release must report exactly these.

## Traps
- Retry until green, without a record.
- One shared test environment for all branches.
- Measuring success by the number of tests.

## Lead angle
Trust is the actual product. If developers say "probably only the test", the platform has failed no matter how fast it is. So my first target would be: fewer than 1 per cent of red runs without a product error.
