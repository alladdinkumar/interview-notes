---
title: Designing a test automation framework
priority: 1
jd: Automation framework design
---
## Keywords to say
layered architecture · separation of concerns · page object · service client · fixtures · dependency injection · parallel-safe · test isolation · configuration per environment · reporting · CI first · design patterns

## 30-second answer
I design a framework in layers: **tests** describe behaviour, a **domain layer** (page objects and API clients) knows how to drive the system, a **core layer** handles drivers, configuration, logging, retries and data, and **CI and reporting** sit around it. The goals are that a new engineer writes a good test on day one, tests run in parallel without sharing state, and a failure explains itself.

## Learn
{{diagram: framework}}

### The order to draw it in, and what to say
1. **Tests** at the top: "Readable, no locators, no HTTP details, one reason to fail."
2. **Domain layer**: "Page objects and service clients. When the UI changes, only this layer changes."
3. **Core**: "Driver and session factory, configuration, waits, logging, test data builders."
4. **System under test** at the bottom.
5. **CI and reporting** at the side: "Every run produces a report with logs, screenshot, trace and request ID."

### Folder layout (Python)
```text
tests/            api/  ui/  perf/  contract/
pages/            page objects and components
clients/          one API client per service
core/             config.py  driver.py  waits.py  logging.py
data/             builders and factories, no shared accounts
conftest.py       fixtures: config, api, page, user
pyproject.toml    pinned versions, markers, lint
```

### The pieces in code
{{code: framework.py}}

### Design patterns, and where they appear
| Pattern | Where |
|---|---|
| Page Object / Component | UI structure in one place |
| Factory | Create a driver for Chrome, Firefox or remote Grid |
| Builder | Test data: `an_order().with_items(3).unpaid()` |
| Strategy | Switch login method, or local and cloud execution |
| Singleton | Configuration, read once. **Not** the driver, that breaks parallel runs |
| Facade | One call for a long set-up: `shop.checkout(user, cart)` |
| Decorator | Retry, timing and logging around calls |

### Framework types
| Type | Idea | Verdict |
|---|---|---|
| Linear (record and play) | Script per test | Fine for a demo only |
| Data-driven | Same steps, many data rows | Good, use parametrised tests |
| Keyword-driven | Non-programmers compose keywords | Useful with Robot Framework |
| Hybrid | Layers + data + optional BDD | What most teams use |

### What makes it scale
- **Isolation:** every test creates its own user and data, through the API, not the UI.
- **Parallel by default:** no shared files, accounts or ports.
- **Speed:** log in through the API and inject the session. Run the smallest relevant set first.
- **Diagnosis:** correlation ID in every request, artefacts only on failure.
- **Ownership:** code review, lint, versioning, and an owner for each folder.

## Interview questions
### Design a test automation framework for our product.
Ask four questions: UI, API or both; language of the developers; release rhythm; number of contributors. Then draw the layers above, name the tools with a reason, explain isolation and parallel runs, show the CI stages, and end with how you would roll it out: one vertical slice in week one, five critical journeys in the first month, then contributions by feature teams.

### Walk me through a framework you built.
Use: problem, design, your part, result. "Regression took [X] hours by hand. I built a [language] framework with [tools]. I designed the client layer, fixtures and CI integration. It cut regression to [Y] minutes and moved [Z] checks from UI to API. What I would change now is [honest point]." The last sentence is what makes it believable.

### Which language do you use for automation, and why?
Python: quick to write, readable by the whole team, and strong libraries for API, data and performance work, with pytest as an excellent runner. If the developers work in TypeScript or Java I would follow them, because shared language means shared ownership. The trade-off is Python's slower execution and weaker typing, which I offset with type hints and linting.

### Explain the Page Object Model and its limits.
A class per page or component exposes user actions, and hides locators. Tests read like behaviour, and a UI change is fixed in one place. Limits: classes grow into giant files, and assertions leak in. I use small **component** objects, return data instead of asserting inside, and keep assertions in the test.

### How do you make tests run in parallel safely?
No shared mutable state: unique data for each test, one driver or browser context per worker, no fixed ports or file names, no dependence on order. I prove it by running in random order and with many workers in CI. Anything that truly cannot be parallel, such as changing global settings, gets a marker and its own serial job.

### How do you keep automation stable when the UI changes often?
Ask developers for test IDs, use role and label locators, move rules to API tests, and keep only journeys at UI level. Put a UI change checklist in the definition of done. Then fewer than a handful of page objects change per release.

### How would you automate a legacy application with no tests?
Do not start with full coverage. First, a smoke test of the top five journeys as a safety net. Second, characterisation tests that record what the system does **today**, even if odd. Third, whenever code changes, add tests there. Coverage grows where the risk is.

### How would you test microservices?
Unit and component tests inside each service with its dependencies stubbed, contract tests between services, a thin set of end-to-end journeys, and resilience tests for slow and failing dependencies. Services should deploy independently, so nothing should require all 40 to be up together.

### Design testing infrastructure for 200 developers.
Treat it as a product. A shared runner with templates, ephemeral environments per pull request, test selection by changed files, a results service that tracks flakiness and duration, quotas so one team cannot starve others, and self-service documentation. Track its SLOs: queue time under two minutes, pull request feedback under ten.

### How do you handle secrets in tests?
Never in the repository. They come from the CI secret store or a vault as environment variables at run time, are short-lived, limited to test environments, and masked in logs. A secret scanner runs on every commit.

### How do you ensure the quality of the test code itself?
Same rules as product code: reviews, lint, types, no copy and paste, and unit tests for the core helpers. I also check that a test can **fail**: break the behaviour once and see it go red.

### How do you migrate from Selenium to Playwright?
Do not rewrite everything. Write new tests in Playwright, run both in CI, move the flakiest and most valuable tests first, and delete tests that no longer earn their place. Keep page objects and data builders behind the same interface so tests change little. Set an end date for the old suite.

### How do you measure the framework's success?
Time from commit to result, flake rate, share of failures that were real defects, time to write a new test, number of teams contributing, and escaped defects in covered areas.

### How do you speed up a three-hour regression suite?
Measure first: the slowest 20 tests and the set-up time. Then parallelise, move checks from UI to API, log in through the API, remove duplicates, select tests by change on pull requests, and run the full set nightly. Three hours to under 20 minutes is realistic, mostly from parallel runs and moving levels.

## Traps
- A framework that is clever but only its author can use.
- A singleton driver, shared accounts, or tests that depend on order.
- Naming tools without explaining layers and trade-offs.
- Building for months before the first useful test runs in CI.

## Lead angle
Add performance reuse: the same API clients and data builders feed the load scripts, so functional and performance tests never disagree about how the API works. Then record response times in functional runs as an early warning.
