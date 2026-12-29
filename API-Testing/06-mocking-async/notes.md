---
title: Mocking and asynchronous flows
priority: 1
jd: API testing (REST), Kafka / messaging, Microservices / distributed systems
---
## Keywords to say
dummy, stub, spy, mock, fake · service virtualisation · WireMock · poll until, not sleep · webhook signature · at least once · duplicate and order · dead-letter queue · correlation ID · eventual consistency · outbox

## 30-second answer
I replace dependencies that are **not under test**, slow, paid or hard to break: a **stub** gives fixed answers, a **mock** also checks how it was called. Too many mocks test only my own assumptions, so contract tests must keep them honest. For asynchronous work I never sleep: I **poll until** a condition holds, with a time limit, and I use a unique ID to find my own message. Then I test what queues really do: duplicates, wrong order, delay and poison messages.

## Learn
### Test doubles
| Kind | What it does | Example |
|---|---|---|
| Dummy | Fills a parameter | Logger that does nothing |
| Stub | Returns prepared answers | Payment returns "declined" |
| Spy | Real or stub, and records calls | Was a mail sent? |
| Mock | Has expectations and fails if they are not met | "Called exactly once" |
| Fake | Simple working version | Database in memory |

**Service virtualisation** is the same idea over the network: a separate server, such as WireMock or MockServer, with states, delays and faults, that several teams can share.

### Waiting correctly
{{code: async_tools.py#wait}}

### Receiving webhooks
{{code: async_tools.py#webhook}}

### What queues promise
| Promise | Meaning | Test |
|---|---|---|
| At most once | May lose | Is losing acceptable here? |
| **At least once** | May repeat, the usual case | Send the same message twice: one effect |
| Exactly once | Only within one system, with conditions | Be suspicious, test the edges |

## Interview questions
### Mock or stub: what is the difference?
A stub supports the test with answers, and I check the **result**. A mock is itself checked: was it called correctly? I prefer stubs, because checks on calls break with each refactoring.

### When do you mock a dependency in API tests, and when not?
Mock when it is outside our control, costs money, is slow, or when I need rare faults such as a timeout. Do not mock the database for queries or our own service under test. And at least one test per dependency uses the real thing or its contract.

### How do you test an API that calls a third-party service?
Three levels: stub with normal answers, errors, delays and strange data; contract test against their sandbox on a schedule, to notice changes; and a small check in production. I also ask what our users see when it is down.

### How do you test asynchronous workflows?
Trigger, then poll for the final state with a time limit, using a correlation ID. Check also the middle states, since the user may see them. Then faults: the consumer is stopped, messages are doubled, out of order, or invalid.

### Why is `sleep(5)` bad?
Too long when it is quick, too short when it is slow. A suite with 200 such tests wastes 15 minutes and still fails sometimes. Polling every 100 ms up to 10 seconds is faster **and** more stable.

### How do you test webhooks when we are the receiver?
Valid signature accepted, wrong or missing refused, old timestamp refused (replay), same event twice handled once, events in wrong order, quick 2xx answer and later processing. When we are the **sender**: retries with growing pauses, what happens after the last retry, and that a slow receiver does not block others.

### How do you test a Kafka consumer?
Component test with a real broker in a container (Testcontainers): produce, poll for the effect. Then duplicate, unknown schema, poison message to the dead-letter topic, restart in the middle (no loss, no double effect), and order within one key. Measure lag under load.

### What is a dead-letter queue, and what do you test?
A place for messages that keep failing. Tests: the bad message arrives there after N attempts, it does **not** block the ones behind it, an alert fires, and it can be sent again after a fix.

### How do you verify side effects such as a mail or an audit entry?
Mail: a test mail server with an API, such as Mailpit. Queue: a test consumer. Audit: read it through an interface or the database. Always search with a unique value from this test, so that parallel runs do not disturb each other.

### What is eventual consistency, and how do you test it?
After a change, readers may see the old value for a while. The requirement needs a number, such as "visible within 5 s". The test polls until it is new, fails after the limit, and also checks that the value never goes **back** to the old one.

### How do you test the "saved but message lost" problem?
The service writes to the database, then crashes before sending. With the **outbox** pattern, the message is stored in the same transaction and sent afterwards. I stop the process between both steps and check that the message goes out after the restart, and that a repeat does no harm.

### What are the risks of heavy mocking?
Green tests and a broken system, because the mock shows how we **believed** the service works. Counter: contract tests, stubs recorded from real traffic, a date on each recording, and some tests without any mock.

### How do you test scheduled jobs?
Make the start callable and the clock adjustable. Then: normal run, no data, very much data, run twice, previous run still active, crash and restart in the middle, and change between summer and winter time.

## Traps
- `sleep` in tests.
- Mocking the code under test.
- Tests that read "the last message" from a shared queue.
- Assuming that messages arrive once and in order.

## Lead angle
List all stubs with an owner and the date they were last compared with the real service. If nobody can fill in the date, you have found your next production incident.
