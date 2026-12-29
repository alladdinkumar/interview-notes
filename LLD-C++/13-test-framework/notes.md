---
title: Design a test framework
priority: 1
jd: Automation framework design, OOP and design patterns, C / C++
---
## Keywords to say
registration, discovery · fixture: before and after, also on failure · assertion: soft, hard, message · isolation: new object per test · runner, filter, parallel · reporter as observer · parameters · retry visible · layers: test, flow, page, client, configuration · driver from a factory, passed in

## 30-second answer
There are two possible questions here. **A test runner like GoogleTest**: tests register themselves, the runner creates a fresh fixture for each, runs before, test and after, catches exceptions and informs reporters. **A UI or API framework on top of one**: layers, where tests only describe behaviour, flows combine steps, page objects and clients know the details, and drivers, configuration and data come from outside. In both cases the same rules: every test **independent**, clearing up **also on failure**, a report that explains the error, and parallel execution planned from the beginning.

## Learn
### Layers of a UI and API framework
{{diagram: framework}}

| Layer | Knows | Does not know |
|---|---|---|
| Test | expected behaviour | locators, waiting |
| Flow | sequence of steps | HTML |
| Page object, API client | locators, addresses | what is expected |
| Driver, configuration, data | browser, environment | the product |

### A small test runner in C++
Registration with a static object, as GoogleTest does it:

{{code: mini_test.cpp#core}}

{{code: mini_test.cpp#macros}}

### Used like this
{{code: mini_test.cpp#tests}}

## Interview questions
### Design a test framework from the beginning. How do you start?
Questions: what is tested (UI, API, device), who writes tests, how many, where do they run, which language does the team know? Then layers, then **one** test from start to end in the pipeline. Only then widen.

### How do tests register themselves in C++?
The macro creates a class and a static object. Its constructor runs before `main` and adds the test to a list.

### Why a new fixture object for every test?
Isolation: no state left over. Order is irrelevant, parallel becomes possible.

### Hard or soft assertion?
Hard ends the test: when continuing makes no sense. Soft collects: check five fields of a form and report all errors at once.

### How do you make sure that clearing up always takes place?
RAII or `teardown` in a block that also runs after an exception. In pytest `yield` in the fixture. Additionally a clearing job in case the process was killed.

### How does the report come in without tests knowing of it?
Observer: runner reports started, passed, failed. Console, JUnit XML, dashboard are listeners.

### How do you prepare for parallel execution?
No global driver, data per test, ports and files with unique names, reporter with a lock. Run in random order from the first day.

### How do you treat retry?
At one place in the runner, limited, and **visible** in the result as "unstable". Never hidden in the page object.

### Which patterns appear?
Factory (driver), builder (data), page object as a facade, observer (report), strategy (environment), decorator (retry, log), template method (sequence of a test).

### How do you measure whether the framework is good?
Time until a new colleague has written a first test (goal: one day), share of failures without a product error, effort when a page changes (one place), running time.

### How do you test the framework itself?
Unit tests for its helpers, and a set of tests that **must** fail: if one of them is green, the framework lies.

## Traps
- A framework for all cases before the first real test exists.
- Base class with 2,000 lines from which all inherit.
- Assertions in page objects.

## Lead angle
Tell the story of a decision **against** something: "we did not build our own report but took Allure". Leaders are recognised by what they leave out.
