---
title: CI/CD pipelines and release strategies
priority: 1
jd: CI/CD, Shift-left / shift-right, Quality metrics / release gates
---
## Keywords to say
continuous integration, delivery, deployment · build once, deploy many · artifact · quality gate · fast feedback · sharding · blue-green · canary · rolling · feature flag · rollback and roll-forward · DORA metrics

## 30-second answer
**Continuous integration** merges and tests small changes many times a day. **Continuous delivery** keeps each version ready to release, with a person deciding. **Continuous deployment** releases automatically. I order the pipeline by speed and value: static checks, unit, component and contract tests in under ten minutes, then smoke and key journeys, and long suites at night. Build **once** and promote the same artifact. Release in small steps, with automatic rollback on bad signals.

## Learn
{{diagram: pipeline}}

### Gates
| Stage | Time | Blocks when |
|---|---|---|
| Lint, types, secret scan | 1 min | Any finding |
| Unit, component, contract | 5 min | Any failure, coverage of changed lines falls |
| Build image, scan it | 3 min | Critical, fixable vulnerability |
| Deploy to test, smoke | 5 min | Any failure |
| Key UI and API journeys, sharded | 10 min | Any failure outside quarantine |
| Performance check | 5 min | Beyond the limit against the baseline |
| Canary in production | 30 min | Errors or latency above the control group |

### Splitting tests evenly
{{code: shard.py#split}}

Splitting by **file count** leaves one shard with all slow tests. Splitting by measured **duration** evens it out. The pipeline is as slow as its slowest shard.

### Release strategies
| Strategy | How | Rollback | Price |
|---|---|---|---|
| Recreate | Stop old, start new | Slow | Downtime |
| Rolling | Replace a few at a time | Medium | Both versions run together |
| Blue-green | Second full environment, switch traffic | Seconds | Double resources |
| Canary | 1%, then more | Seconds, few users affected | Needs good metrics |
| Feature flag | Code is there, but switched off | Seconds | Old flags pile up |

### The four DORA metrics, and a fifth
Deployment frequency, lead time for changes, change failure rate, time to recover from a failed deployment. A newer fifth one measures rework: unplanned deployments to fix problems.

## Interview questions
### What is the difference between continuous delivery and continuous deployment?
Both keep each version releasable. In delivery, a person presses the button. In deployment, every version that passes goes to production automatically. That needs strong tests, monitoring and quick rollback.

### How does testing fit into CI/CD?
At each stage with a clear question. Before merge: "Is this change right?" After deployment to test: "Does it work together?" In production: "Is it healthy for real users?" The earlier, the faster and narrower.

### Should end-to-end tests run on every commit?
A few, yes: 5 to 10 key journeys in under ten minutes. The full set runs after merge or at night. If all run on each commit, people wait an hour and begin to bypass the checks.

### The pipeline takes 60 minutes. How do you make it faster?
Measure each step first. Then: run independent jobs in parallel, shard tests by duration, cache dependencies and image layers, remove duplicate tests, move UI checks to the API, use stubs for slow services, choose tests by change, larger runners for the bottleneck. Target: ten minutes before merge.

### A flaky suite blocks releases. What do you do?
Today: put the unstable tests into quarantine, with ticket, owner and date, so the gate is trustworthy again. This week: fix the most frequent cause, usually waiting or shared data. Lasting: a flakiness rate per test, and a limit on the quarantine. A retry only with recording, never silently.

### The pipeline is green, but production breaks. What do you examine?
What differed: configuration, data, traffic, scale, permission, dependency versions. Which test should have found it, and does it exist? Then a change to the **system**: the same artifact and configuration checks in each stage, a canary, an additional contract test.

### What is a quality gate?
An automatic decision with a clear rule: tests, coverage of new code, vulnerabilities, performance against baseline. Few, trusted and quick. An exception needs a name and a reason, and is recorded.

### What does "build once, deploy many" mean?
One artifact is built, tested and moved through all environments. Only the configuration differs. If you rebuild for production, you release something that nobody has tested.

### Blue-green or canary?
Blue-green switches everybody at once and can switch back at once. Canary shows the change to a few and compares, so it finds problems that only real traffic shows. Canary needs enough traffic for a meaningful comparison.

### How do you test database changes in continuous delivery?
Changes must work with old **and** new code: expand, migrate, contract. In the pipeline: apply on a copy with realistic size, measure time and locks, run the old version's tests against the new schema, and test the way back.

### Rollback or roll-forward?
Rollback when the last version is known to be good and data allows it. Roll-forward when the database has changed and cannot go back, or when the fix is tiny and safe. Decide beforehand which one applies to each release.

### How do you handle secrets in a pipeline?
From a vault or the CI secret store, only for the job that needs them, short-lived where possible, for example by OIDC instead of stored cloud keys. Masked in logs, and not available to pull requests from strangers.

### What is DevSecOps?
Security checks as part of the normal pipeline: secret scan, dependency scan, static analysis, image scan, and a dynamic scan on the test environment. Start by reporting, then block only **new critical** findings, or the teams will switch it off.

### How do you decide which tests block production?
Those whose failure means a customer cannot do something important, or loses data or money. All others report. The list is short, agreed with product and reviewed each quarter.

### How would you troubleshoot a failed deployment?
Which step failed? Read events and logs of the new version, compare configuration with the last good one, check health probes, secrets, image version, database migration. If users are affected: roll back first, and analyse afterwards.

### Design a pipeline for a web application.
Draw the picture above. Give times, say what blocks, what runs in parallel, where the data comes from, how you release and what triggers a rollback. End with what you would build **first**: commit checks and a smoke test after deployment.

## Traps
- "CI/CD means Jenkins."
- Automatic retry of all failed tests.
- Different builds for each environment.
- A gate that everybody knows how to skip.

## Lead angle
Report the pipeline like a product: median time to feedback, share of false alarms, time blocked. If developers wait 40 minutes, ten times a day in a team of 20, this is your best improvement project.
