---
title: Flaky tests and suite reliability
priority: 1
jd: Flaky tests / reliability of suites
---
## Keywords to say
non-deterministic · quarantine · root cause not retry · explicit wait · test isolation · order dependence · race condition · flake rate · hermetic · same commit, different result

## 30-second answer
A flaky test passes and fails on the **same code**. It is dangerous because people stop believing red builds, and real defects slip through. I detect flakes by data, quarantine them quickly so they stop blocking others, then fix the cause: timing, shared state, order, environment, or a real race in the product. Retries are for collecting evidence, not a cure.

## Learn
### Causes and cures
| Cause | Sign | Cure |
|---|---|---|
| Timing | Fails on slow machines, passes with a sleep | Wait for a condition, never for a time |
| Shared data | Fails only in parallel | Each test creates its own user and records |
| Order dependence | Passes alone, fails in the suite | Clean set-up for each test, run in random order |
| Environment | Whole groups fail together | Containers, health check before the run |
| External service | Fails when the internet is slow | Stub it, test the real one in a separate job |
| Time and randomness | Fails at midnight or on the 31st | Control the clock, log the seed |
| Resource limits | Fails late in long runs | Close browsers, connections, files |
| **Product race** | Rare, no test fault found | It is a real defect. Report it |

### The process
1. **Detect:** store each result with commit and test name. Same commit with both outcomes is a flake.
2. **Rank:** failure rate × number of runs = pain.
3. **Quarantine** within a day: still runs, does not block, has an owner and a **deadline of two weeks**.
4. **Reproduce:** run it 100 times, in parallel, with limited CPU, in random order.
5. **Fix or delete.** A test nobody will fix gives no protection.
6. **Prevent:** new tests run 20 times before they are merged.

### Why small rates hurt so much
If each of 500 tests fails 0.1% of the time for no reason, the chance that a run is green is 0.999^500 ≈ 61%. Four in ten builds are red for nothing. That is the number to show a manager.

### Finding flakes from results
{{code: flaky.py#detect}}

## Interview questions
### How do you handle flaky tests?
Give the six-step process above in under a minute, then one real example with cause and result. Stress two points: quarantine has a deadline, and some flakes are product defects.

### A test passes locally but fails in CI. How do you investigate?
List the differences: speed and CPU, headless and screen size, parallel runs, data, time zone and language, network access, versions. Get the evidence first: screenshot, trace, logs from the failed run. Then reproduce **in the CI container** locally with limited CPU. The most common answers are a missing wait and shared data.

### Is it acceptable to retry failed tests?
One automatic retry is acceptable if the first failure is **recorded** as a flake and shown on a dashboard. Without that record, retries hide races that users will hit. I never retry performance tests this way. I run several iterations and compare the median.

### How do you prevent flakiness in UI tests?
Stable locators, waits on conditions, set-up through the API, one independent user for each test, animations off, third-party calls blocked, and as few UI tests as possible.

### How do you prove a flaky test is fixed?
With numbers. If it failed 5% of the time, 20 green runs prove little: the chance of that by luck is 0.95^20 ≈ 36%. I run it about 60 times, where luck is under 5%, and preferably 100 times, under the same stress that made it fail.

### 30% of your suite is flaky and developers ignore it. What is your plan?
Week one: measure, and split the suite into a trusted set that blocks and the rest that informs. The build becomes meaningful again at once. Then fix by common cause, not test by test, because usually two or three causes explain most of it. Publish the flake rate weekly, and bring tests back only after they prove stable.

### How do you tell a flaky test from an intermittent product bug?
Look at what the product did, not what the test saw. If logs show a wrong response, a lost update or an exception, the product is at fault. If the product was right and the test looked too early, the test is at fault. When unsure, I treat it as a product defect until shown otherwise.

### How would you design a flake detection service?
Collect results for each test, commit and attempt. A test is suspect when results differ on one commit. Keep a rolling failure rate, open a ticket for the owner above a limit, quarantine automatically above a higher one, and release it after a run of passes. The hard part is a stable name for each test when files move.

## Traps
- `sleep(5)` as a fix. It is slower and still fails on a slower day.
- Quarantine with no owner, which becomes a graveyard.
- Blaming the environment without evidence.
- Forgetting that a flake may be a concurrency defect in the product.

## Lead angle
Set a budget: flake rate under 1% of runs, and no quarantined test older than two weeks. Performance suites have the same problem with a different name, **noise**, and the same cure: controlled environment, repeats, and a statistical threshold.
