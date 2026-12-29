---
title: Security testing for QA leads
priority: 2
jd: Security testing
---
## Keywords to say
OWASP Top 10 · broken access control · injection · authentication and authorisation · SAST · DAST · dependency scanning · threat modelling · least privilege · penetration test · security in the pipeline

## 30-second answer
I am not a penetration tester, but I make sure the common risks are covered every day: **authorisation tests** in the API suite, static and dependency scans on each pull request, a dynamic scan nightly, secrets scanning, and a specialist penetration test before major releases. The most valuable part QA can own is access control, because scanners cannot know who **should** see what.

## Learn
### OWASP Top 10, 2025 edition, with a test for each
| Risk | A test QA can run |
|---|---|
| A01 Broken access control (now includes server-side request forgery) | Change the ID in the URL, call an admin API as a normal user |
| A02 Security misconfiguration | Default passwords, debug pages, missing security headers |
| A03 Software supply chain failures | Dependency and image scan, pinned versions, signed builds |
| A04 Cryptographic failures | HTTP redirect to HTTPS, no secrets or personal data in logs |
| A05 Injection | Quotes and script tags in every input, checked at the output |
| A06 Insecure design | Threat model, abuse cases such as unlimited coupon attempts |
| A07 Authentication failures | Lockout, session change after login, token expiry, password reset |
| A08 Software or data integrity failures | Tampered webhook, unsigned update, changed cookie |
| A09 Security logging and alerting failures | Does a failed login burst raise an alert? |
| A10 Mishandling of exceptional conditions | Force errors: does it fail closed, with no stack trace? |

### Which scan runs where
| Type | Looks at | When | Limits |
|---|---|---|---|
| SAST | Source code | Pull request | False positives, no runtime view |
| SCA | Dependencies | Pull request and daily | Finds known issues only |
| Secret scan | Commits | Before push and in CI | Patterns only |
| DAST | Running application | Nightly | Shallow without login and good paths |
| Penetration test | Everything, by people | Yearly and major changes | A moment in time |

### Authorisation matrix as a test
{{code: access.py#matrix}}

### Threat modelling in 30 minutes
Draw the data flow, mark where trust changes, and at each crossing ask the **STRIDE** questions: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege. Write the top five as test ideas.

## Interview questions
### How do you include security testing in an agile team?
Small and continuous. An abuse case next to acceptance criteria in refinement, authorisation tests with the feature, scans in the pipeline with an agreed rule for what blocks, and a named security contact. A yearly penetration test then confirms and does not surprise.

### What is the difference between authentication and authorisation?
Authentication proves **who** you are. Authorisation decides **what** you may do. HTTP 401 means not authenticated, 403 means authenticated but not allowed. Most serious API flaws are authorisation flaws.

### How would you test for SQL injection?
Send a quote and see whether behaviour changes, then conditions such as `' OR '1'='1`, and time-based input. Automate with a scanner on a test environment that I am allowed to test. Then check the real defence: parameterised queries, confirmed by code review or a static rule. Input filtering alone is not a fix.

### What is cross-site scripting, and how do you test it?
Untrusted input is shown as code in another user's browser. Types: stored, reflected, DOM-based. I submit harmless markers in every field and check how they are **rendered** wherever they appear, including emails, exports and admin screens. Defences are output encoding by context and a content security policy.

### What is CSRF?
A malicious site makes the user's browser send a request to our site with its cookies. Test by replaying a state-changing request without the token, or from another origin. Defences are anti-CSRF tokens and `SameSite` cookies. APIs that use a bearer token in a header are not exposed in the same way, because browsers do not attach it automatically.

### What is broken object level authorisation?
The API checks that you are logged in, but not that the object is **yours**. `GET /orders/123` returns another customer's order. It is first on the OWASP API list. I test it with two users: everything created by A is requested, changed and deleted by B, and must be refused.

### A scanner reports 400 findings. What do you do?
Do not forward them. Remove duplicates and false positives, group by cause, rank by exploitability and exposure. Fix the top group, set the pipeline to block only **new** high findings, and reduce the old ones on a schedule. Otherwise the team switches the scanner off.

### How do security and performance testing meet?
Resource exhaustion. No rate limit, unbounded page size, expensive search, large uploads, and password hashing under a login storm are both security and performance problems. My load scripts reuse those cases, with approval and in an isolated environment.

### You find a serious vulnerability the day before release. What do you do?
Report privately to the security contact and the engineering lead, not in a public channel. Give impact, how to reproduce, and whether it is already in production. If it is new, the recommendation is to hold or disable the feature. If it is already live, releasing changes nothing about that risk, and the fix becomes the urgent work.

## Traps
- "The security team handles that."
- Testing systems without written permission. Always mention authorisation and scope.
- Hiding a button and calling it access control.
- Logging tokens and card numbers in test reports.

## Lead angle
Own the authorisation matrix. Generate the tests from a table of roles and endpoints, and fail the build when a new endpoint has no row. That closes the most common serious gap with a few hundred cheap API tests.
