---
title: Test pyramid, shift-left and shift-right
priority: 1
jd: Shift-left / shift-right, Test strategy / planning
---
## Keywords to say
test pyramid · fast feedback · shift-left · shift-right · contract tests · testability · canary · feature flag · production monitoring · cost of a defect · ice-cream cone

## 30-second answer
The **test pyramid** says most tests should be small and fast, fewer should cross service boundaries, and only a handful should drive the UI. **Shift-left** means finding problems earlier: reviews, unit and contract tests, static analysis, performance checks on every merge. **Shift-right** means learning from production safely: canaries, feature flags, monitoring and synthetic checks. A lead uses both, because some failures only exist at real scale.

## Learn
{{diagram: pyramid}}

### The levels, and what each one can catch
| Level | Speed | Catches | Cannot catch |
|---|---|---|---|
| Static analysis, types | Seconds | Typos, unsafe calls, leaked secrets | Wrong behaviour |
| Unit | Milliseconds each | Logic, boundaries, error paths | Wiring between parts |
| Component or service | Seconds | One service with its real database | Mismatch with other services |
| Contract | Seconds | Two services that disagree on a message | Whether the journey makes sense |
| API or integration | Seconds to minutes | Real calls, permissions, data | Layout and browser issues |
| UI end-to-end | Minutes | A complete journey | Which part broke |
| Exploratory | Hours | What nobody thought of | Regressions, over and over |

### The shapes to know
- **Pyramid:** many unit, some service, few UI. The default.
- **Ice-cream cone:** mostly manual and UI tests. Slow, flaky, and the usual state of a team asking for help.
- **Trophy or honeycomb:** most tests at the service level. Sensible for microservices, where the logic is thin and the risk is in the connections.

The shape is a result, not a target. Ask "what is the cheapest level that would catch this?" for each risk.

### Shift-left in practice
1. QA joins refinement and asks for examples and limits before code is written.
2. Testability is a requirement: test IDs, seedable data, clocks that can be controlled, health endpoints.
3. Static checks and unit tests run before the push, API and contract tests on the pull request.
4. A two-minute performance smoke test on each merge compares with the last good build.
5. Security scanning of code and dependencies runs in the same pipeline.

### Shift-right in practice
| Method | What it tells you |
|---|---|
| Canary release | Error rate and latency on 1 to 5% of real traffic, with automatic rollback |
| Feature flag | Turn a feature on for staff first, off in seconds |
| Synthetic monitoring | A scripted journey every minute from several regions |
| Shadow traffic | New version answers real requests, results compared, users never see them |
| Chaos experiment | Whether failover works when a real dependency dies |

## Interview questions
### Explain the test automation pyramid.
Many fast unit tests at the bottom, fewer service or API tests in the middle, very few UI tests at the top. The reasons are cost and diagnosis: a unit test runs in milliseconds and points at the line, a UI test takes a minute and tells you only that something is wrong. I treat it as guidance. For a set of microservices I would hold more weight in the middle with contract tests.

### Your team has 800 UI tests and 50 unit tests. What do you do?
That is the ice-cream cone. I would not delete anything on day one. First, stop the growth: new checks go to the lowest sensible level. Second, rank UI tests by run time, flake rate and defects found. Third, move rule checks to the API, merge journeys that overlap, and delete tests that never found anything. Fourth, agree with developers that unit tests are part of done. I would report the pipeline time falling month by month.

### What does shift-left mean, and how have you done it?
Moving the discovery of problems earlier, where they are cheap. Describe one concrete change: "We reviewed acceptance criteria with examples before development, and moved the API suite from nightly to the pull request. Defects found after merge dropped, and the test phase at the end of the sprint disappeared." Use your own numbers.

### What is shift-right? Is it not risky?
It is learning from real traffic, with protection. The risk is limited by exposing a small percentage, watching error rate and latency, and rolling back automatically. The risk of **not** doing it is believing a staging environment behaves like production, which it never fully does.

### How do you shift performance testing left?
In three layers. Micro-benchmarks for hot code. A short API load test on each merge, compared with a baseline on the same hardware. Then the full-scale test before release, which should now confirm rather than discover. The first two catch most regressions, such as a missing index or a new call in a loop.

### Who writes the unit tests?
Developers, with the code. QA influences them: reviewing what is covered, pairing on edge cases, and showing which escaped defects a unit test would have caught.

### What makes a system testable?
You can **control** its inputs (data, time, dependencies), **observe** its outputs (logs, metrics, stable identifiers), and **isolate** a part of it. If any one is missing, tests become slow or flaky, so I raise it at design review.

### Do we still need end-to-end tests if we have contract tests?
A few. Contract tests prove that two services agree on messages. They do not prove that ten correct services add up to a working purchase. I keep five to fifteen journeys that represent money or safety.

### When is a manual test phase still right?
Regulated sign-off, hardware in the loop, a completely new user experience, and a high-risk one-off migration. I would still automate the setup and the evidence.

## Traps
- Quoting exact ratios such as 70/20/10 as if they were a law.
- "Shift-left" as "testers start earlier" with nothing else changed.
- Calling production monitoring "testing in production" without mentioning limits and rollback.
- Mocking everything at unit level, then being surprised when integration breaks.

## Lead angle
Show the money: a defect found in review costs minutes, in system test costs days, in production costs an incident. Then ask for the change that moves the most defects one level earlier, using the last quarter's defects as evidence.
