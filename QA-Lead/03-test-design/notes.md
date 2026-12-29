---
title: Test design techniques and "test this" questions
priority: 1
jd: Test case design
---
## Keywords to say
equivalence partitioning · boundary value analysis · decision table · state transition · pairwise · error guessing · exploratory charter · positive and negative · oracle · traceability

## 30-second answer
Test design is choosing a **small set of tests that finds the most risk**. I split inputs into groups that behave the same (equivalence partitioning), test the edges (boundary values), use decision tables for rules, state diagrams for workflows, and pairwise when combinations explode. Then I add negative, security, performance and exploratory tests, which specifications rarely mention.

## Learn
### The techniques, with one example each
| Technique | Use when | Example |
|---|---|---|
| Equivalence partitioning | Many inputs behave alike | Age 18 to 60: one value below, one inside, one above |
| Boundary values | Ranges and limits | 17, 18, 19, 59, 60, 61 |
| Decision table | Several conditions decide the result | Member? Coupon? Total over 1000? gives eight rules |
| State transition | Behaviour depends on history | Order: placed, paid, shipped, cancelled. Try "cancel after shipped" |
| Pairwise | Too many combinations | 4 browsers × 3 systems × 3 languages = 36, pairwise covers all pairs in about 12 |
| Error guessing | You know typical mistakes | Empty, null, spaces, emoji, very long, duplicate, double click |

### A structure for any "how would you test X" question
Say **SFDPOT-style** headings without the acronym, and ask questions first:

1. **Clarify**: who uses it, what are the limits, which platforms?
2. **Main path**: the thing works.
3. **Inputs**: valid, invalid, boundary, empty, huge, special characters.
4. **States and interruptions**: refresh, back, network loss, double submit, timeout.
5. **Integrations**: what if the dependency is slow, down, or wrong?
6. **Security and permissions**: another user's data, injection, session.
7. **Performance**: load, large data, concurrent users.
8. **Compatibility, accessibility, languages, time zones.**
9. **Prioritise**: which five would I automate first, and at which level?

### Worked example: login page
- **Main:** valid user reaches the right page, session created.
- **Negative:** wrong password, unknown user (same message for both, so accounts cannot be discovered), locked, expired, empty.
- **Input:** case sensitivity, spaces, very long, Unicode, paste, SQL and script injection.
- **Security:** HTTPS, lockout or rate limit, secure cookie flags, session changes after login, logout ends the session, back button after logout.
- **Performance:** login storm at 9 a.m., password hashing cost on CPU.
- **Usability:** Enter key, password managers, keyboard only, screen reader labels.

### Worked example: payment
Success, decline, timeout **after** the bank charged, double click, retry with the same idempotency key, partial refund, currency rounding, callback received twice or late, reconciliation between our records and the provider, and card data never in logs.

### Smoke, sanity, regression, retest
| Type | Question it answers | Size |
|---|---|---|
| Smoke | Is the build worth testing at all? | Wide and shallow, minutes |
| Sanity | Does this one fix or area look right? | Narrow and deep |
| Regression | Did we break anything that worked? | Large, automated |
| Retest | Is this exact defect fixed? | One case |

## Interview questions
### Explain boundary value analysis and equivalence partitioning.
Partitioning groups inputs the system should treat alike, so one value per group is enough. Boundary analysis tests at and next to the edges, because that is where `<` and `<=` mistakes live. For a field accepting 1 to 100: partitions are below, inside and above; boundaries are 0, 1, 2, 99, 100, 101.

### What is the difference between verification and validation?
Verification asks "are we building it right?", through reviews, static analysis and checks against the specification. Validation asks "are we building the right thing?", by running it against what users need. A feature can match its specification perfectly and still be the wrong feature.

### Test case, test scenario: what is the difference?
A scenario is what to test, in one line: "user pays with an expired card". A test case is how: preconditions, steps, data and expected result. I keep scenarios for discussion and coverage, and write full cases only where precision matters, such as compliance.

### Black-box, white-box and grey-box testing?
Black-box tests behaviour without looking inside. White-box uses the code, aiming at branches and paths. Grey-box is what most SDETs do: test through the API but use knowledge of the design, such as checking the database row or the queue message.

### Unit, integration, system and end-to-end tests?
Unit tests one function in isolation. Integration tests two or more real parts together, such as service and database. System tests the whole application against requirements. End-to-end tests a user journey across all systems including third parties. Cost and flakiness rise at each step, so the number of tests should fall.

### Smoke versus sanity?
Smoke is broad and shallow, run on every build to decide whether to continue. Sanity is narrow, run after a specific change to see whether that area makes sense. Smoke should always be automated.

### How would you test a login page?
Give the grouped answer above in about two minutes, then say what you would automate: "The positive path as one UI test. The rules, lockouts and error messages at the API level. Injection through a scanner. A login load test, because password hashing is CPU-heavy by design."

### How would you test a file upload?
Allowed and forbidden types, checked by **content**, not only the extension. Zero bytes, exactly at the limit, over the limit. Same name twice, odd characters in the name, path tricks such as `../`. Interrupted upload, parallel uploads, virus file (the EICAR test file), storage full. Then who can download it afterwards.

### How would you test role-based access?
Build a table of roles against actions and automate it at the API level, because hiding a button is not security. For each cell assert allowed or denied. Add: change a role during a session, access another tenant's record by changing the ID, and an expired or missing token.

### How would you test a feature that depends on a third party that is down?
Stub it from the contract and test all its behaviours: success, error codes, slow, malformed, empty. Keep a small scheduled suite against their sandbox to detect drift. Then test **our** behaviour when it fails: timeout, retry with backoff, circuit breaker, clear message.

### Only the backend changed and the UI is the same. What do you test?
API regression on changed endpoints, contract compatibility for all consumers, data migration and existing records, performance compared with the previous build, and a small UI smoke test. Then logs and metrics, because backend errors are often hidden by the UI.

### How do you test a dashboard's numbers?
Start from known data with answers worked out by hand. Compare the API with a direct SQL query, then the UI with the API. Test time zones, day boundaries, empty periods, late data, rounding and filters combined. Finally check a large date range for speed.

### What is exploratory testing, and how do you manage it?
Learning, designing and executing at the same time. I manage it with charters: a mission, 60 to 90 minutes, and notes of what was covered and found. It is where the unexpected defects come from, and good findings become automated tests.

### How do you test on many browsers and devices without exploding the effort?
Use real usage data to select the top combinations, pairwise for the rest, run the full suite on one browser and only critical journeys on the others, and use a device cloud for rare ones. Review the list each quarter.

### How do you do accessibility testing?
Automated scanning with a tool such as axe in CI catches roughly a third to a half of issues, such as missing labels and poor contrast. The rest is manual: keyboard-only use, visible focus, screen reader, zoom at 200%. The usual target is WCAG 2.2 level AA.

### How do you know your tests are enough?
Coverage of **risks** and requirements first, then code coverage as a hint to find untested areas, then mutation testing on critical modules to see whether tests fail when code is broken. The final evidence is the escape rate: how many defects reach users, and which level missed them.

## Traps
- Listing 40 cases with no order. Group them, then prioritise.
- Jumping in before asking about users and limits.
- Forgetting concurrency, interruption and time zones.
- Treating 100% line coverage as proof. A test with no assertion covers lines too.

## Lead angle
Always end with levels and priority: "Of these, eight are API tests, two are UI, one is a load test, and I would explore the interruption cases by hand." It shows you spend effort on purpose.
