---
title: API framework with pytest
priority: 1
jd: API testing (REST), pytest, Automation framework design
---
## Keywords to say
client layer · fixture · session with retries · schema check · independent test data · parametrize · timeouts always · request ID in the report · idempotency key · environment by configuration · logs without secrets

## 30-second answer
Three layers. A **client** knows addresses, sign-in, timeouts and logging. **Fixtures** give each test a client and its own data. **Tests** speak only in business terms and assert on results. Tests never build addresses or tokens. The framework reads the environment from configuration, runs in parallel because no data is shared, and prints request, response and trace ID when something fails.

## Learn
{{diagram: framework}}

### Layout
```text
api_tests/
  client.py        one class per service: orders, users
  conftest.py      fixtures: base address, signed-in clients, test data
  schemas/         JSON schemas or models
  tests/
    test_orders.py
  pytest.ini       markers, default options
```
This topic's folder holds a small version that really runs, with its own shop API: `python test_orders.py`.

### The client
{{code: client.py#client}}

Why it is written this way:
- **A timeout on every call.** `requests` waits forever by default.
- **Returns the response** and does not raise, so negative tests are easy.
- **One place** for sign-in, headers and logs. The token never reaches the log.

### Fixtures
{{code: conftest.py#fixtures}}

### Tests
{{code: test_orders.py#tests}}

## Interview questions
### How would you design an API automation framework from scratch?
Name the layers and the reason for each. Then the decisions: Python with pytest and `requests`, configuration from the environment, data created through the API, schema checks, parallel runs, report with request and response, stages in CI. Finish with what you would **not** build at first: your own report tool or a keyword language.

### Why put a client layer between tests and `requests`?
One change of address, header or sign-in is one edit. Tests read like business rules. Logging, timeouts and retries are the same everywhere.

### Should the client retry on failure?
Not for assertions, and carefully for connections. A retry on 500 hides real defects. I allow it only for connection errors in unstable environments, for idempotent calls, and I count them in the report. The product's own retry behaviour is tested on purpose, with a stub.

### How do you manage test data?
Each test creates what it needs through the API, with unique values, and does not depend on order. Clean-up runs in the fixture after `yield`, and a nightly job removes leftovers. For shared environments each run has a prefix.

### How do you handle sign-in in the suite?
One token for each role and session, from a fixture, renewed when it expires. Credentials come from the CI secret store. Some tests sign in themselves, because sign-in is what they test.

### What do you test for a newly delivered endpoint?
In this order: normal case with all fields checked, required fields missing, boundaries and wrong types, not signed in, another user's resource, duplicates and repeats, side effects, error format, response time, and the schema compared with the documentation.

### Give me negative tests for "create user".
Missing, empty and null for each required field, invalid and very long mail address, existing mail address (also with other upper and lower case), short password, wrong types, extra field such as `"role": "admin"`, broken JSON, wrong content type, script or SQL in the name, and two identical requests at the same moment.

### What is mass assignment, and how do you test it?
The API stores each field it receives, also those the user must not set. Send `"role": "admin"` or `"price": 0`, then read the object back. It must be ignored or rejected.

### Request chaining: what makes it fragile?
Test 3 needs the result of test 2, so one failure hides others, parallel runs are impossible, and single tests cannot be run alone. I create the state in fixtures and keep one real end-to-end chain as its own test.

### Data-driven tests: when do they stop being useful?
When the cases need different steps or different checks, and the table gets columns full of conditions. Then separate tests are clearer. Up to there, `parametrize` with readable IDs is ideal.

### How do you make failures easy to analyse?
The assertion message has method, address, status, body and request ID. With the ID, a developer finds the server log in seconds. Secrets are masked.

### Postman, REST Assured or `requests`: how do you choose?
Postman for exploring and sharing. It runs in CI with Newman, but code review and reuse are weak. REST Assured for Java teams. `requests` with pytest for Python teams. The language of the team decides, more than features do.

### How do API tests fit into the pipeline?
Contract and component tests with stubs on each change, in a few minutes. Smoke tests after each deployment. The full suite in parallel on the integration environment. Read-only checks in production.

### Your API suite has become flaky. Where do you look?
Shared data, order dependence, fixed waits for asynchronous work, clocks and time zones, an unstable shared environment, and rate limits hit by parallel runs. I run one test 50 times alone, and then together with others. This separates product problems from test problems.

### How do you keep the suite maintainable for years?
Review like production code, delete tests that never fail and cover nothing new, no copied clients, dependencies updated monthly, an owner for each area, and a limit for the total time.

## Traps
- No timeout on requests.
- `assert response.ok` as the only check.
- Tokens in logs or in the repository.
- Tests that must run in order.

## Lead angle
Count how long a new colleague needs to add one test for a new endpoint. Under one hour means the framework is good. Track that number, not the number of utility classes.
