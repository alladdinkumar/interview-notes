---
title: Schema and contract testing
priority: 1
jd: Contract testing, API testing (REST), Microservices / distributed systems
---
## Keywords to say
OpenAPI · JSON Schema · breaking change · backward compatible · consumer-driven contract · Pact · broker and can-i-deploy · provider states · versioning · deprecation · tolerant reader

## 30-second answer
A **schema** says what the messages look like. A **contract test** proves that both sides agree, without running them together. In **consumer-driven** contracts, each consumer records what it really uses, and the provider verifies this in its own pipeline before release. It replaces many slow end-to-end tests between services. It does **not** test business logic, so functional tests remain. In CI I also compare the new OpenAPI file with the released one to stop breaking changes.

## Learn
{{diagram: contract}}

### Which test answers which question
| Test | Question | Both running? |
|---|---|---|
| Schema validation | Does this answer have the right form? | Only the provider |
| Consumer-driven contract | Does the provider still deliver what **this consumer uses**? | No |
| OpenAPI comparison | Did we break the published interface? | No, only two files |
| Integration test | Do the two work together? | Yes |
| End-to-end | Does the journey work? | Everything |

### Breaking or not?
| Change | Request | Response |
|---|---|---|
| Add an optional field | Safe | Safe, if consumers ignore unknown fields |
| Add a required field | **Breaking** | Safe |
| Remove a field | Usually safe | **Breaking** |
| Change a type, or rename | **Breaking** | **Breaking** |
| Add a value to a list of choices | Safe | **May break** consumers with a fixed list |
| Stricter validation | **Breaking** | |
| Same form, other meaning (euro → cent) | **Breaking, and no tool sees it** | **Breaking** |

{{code: contract.py#compare}}

### How Pact works
1. The consumer's unit test talks to a mock, and the expectations are written into a pact file.
2. The file goes to a **broker**.
3. The provider's pipeline replays each request against the real provider and compares, with **matchers** (type, pattern) and not exact values.
4. **Provider states** prepare data: "order 17 exists".
5. Before deployment, `can-i-deploy` asks the broker whether these versions fit together.

## Interview questions
### What is contract testing, and how is it different from integration testing?
Contract tests check the **agreement** on each side alone, so they are fast and point to the guilty side. Integration tests run both and also find problems with network, configuration and data. I use many of the first and few of the second.

### What does consumer-driven contract testing need from the organisation?
Both teams must take part. The provider must accept that a consumer's contract can stop its build. It needs a broker, agreed ownership, and a way to discuss new expectations. Without that, it becomes a red build that everybody ignores. For public APIs with unknown consumers it does not fit; there I compare OpenAPI versions.

### JSON Schema validation or field-by-field assertions?
Schema for form: types, required fields, patterns. Assertions for **meaning**: the total is price × quantity. Both together. I also set `additionalProperties` to false in tests of my own provider, to notice leaked fields.

### What is a breaking change, and how do you catch one automatically?
Any change that makes a working client fail. Use the table. In CI, compare the OpenAPI file of the branch with the released one, and fail unless the version was raised. For the parts no tool sees, such as a changed meaning, keep examples in tests.

### How should APIs be versioned, and what does it mean for tests?
In the path (`/v2`), a header, or by date. The path is the most visible. Better still, change without breaking, so that a new version is rare. Tests: the old version's suite stays and must pass until it is switched off, plus a test for the deprecation notice.

### How do you verify backward compatibility?
Run the **previous** release's test suite and client against the new server. During a rolling release both versions work side by side, so I also test old service with new database and new service with old messages in the queue.

### Where does OpenAPI fit into API testing?
It is the source for schema validation, generated clients and stubs, negative test ideas, and coverage: which endpoints and status codes have no test? Tools such as Schemathesis generate many inputs from it. First check that the file tells the truth, by validating real answers.

### How do you handle schema drift?
Validate real traffic samples or test responses against the published schema, and alert on differences. For events, use a schema registry that refuses incompatible changes at the time of publishing.

### How do you test an API with no documentation?
Record traffic from the application with browser tools or a proxy, ask the developers, read the code or routes. Explore with small changes, write down what I learn as an OpenAPI file, and have it confirmed. The document is then a result of the testing.

### Provider or consumer changed first: who breaks?
Rule: expand, migrate, contract. The provider adds the new field and keeps the old. Consumers move. The provider removes the old when the broker or the logs show that nobody uses it.

### Can contract tests replace end-to-end tests?
They replace those that exist only to check that services understand each other. A few journeys remain, because contracts do not prove configuration, network, sign-in between services, or the business result.

## Traps
- Exact values in contracts, so each data change breaks the build.
- Contract tests for business rules.
- Contracts written by the provider alone and called consumer-driven.
- "We have OpenAPI", while nobody checks that it matches reality.

## Lead angle
Begin with the one pair of services that breaks most often, show how many hours of failed integration it cost last quarter, and compare after two months. Contract testing spreads by example, not by decree.
