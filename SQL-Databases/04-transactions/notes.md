---
title: Transactions and isolation
priority: 2
jd: SQL / databases, Microservices / distributed systems
---
## Keywords to say
ACID · commit, rollback · dirty read, non-repeatable read, phantom, lost update, write skew · read committed, repeatable read, serializable · MVCC: readers do not block writers · optimistic (version) or pessimistic (`SELECT … FOR UPDATE`) · deadlock: same order, retry · saga, outbox

## 30-second answer
A transaction makes several changes **all or nothing**. ACID means atomic, consistent, isolated, durable. **Isolation** has levels: the higher the level, the fewer strange effects, and the more waiting or retries. Most databases start with **read committed**, where a **lost update** is still possible: two users read 10, both write 9. I prevent it with an atomic `UPDATE … SET stock = stock - 1 WHERE stock > 0`, with a **version column**, or with a lock. As a tester I run exactly this case: two sessions, the same row, at the same time.

## Learn
### All or nothing
{{code: transactions.py#transfer}}

### Lost update, and two repairs
{{code: transactions.py#lost}}

### Isolation levels
| Level | Dirty read | Non-repeatable read | Phantom |
|---|---|---|---|
| Read uncommitted | possible | possible | possible |
| Read committed | no | possible | possible |
| Repeatable read | no | no | possible in the standard |
| Serializable | no | no | no |

- **Dirty read**: seeing changes that are not committed.
- **Non-repeatable read**: the same row has another value at the second read.
- **Phantom**: the same search finds new rows.
- **Write skew**: two transactions read the same rule, each changes a different row, and together they break it. Example: both doctors on call sign off at the same moment.

Defaults: read committed in PostgreSQL, Oracle and SQL Server, repeatable read in MySQL InnoDB.

## Interview questions
### What does ACID stand for?
**Atomic**: all or nothing. **Consistent**: rules such as foreign keys hold before and after. **Isolated**: parallel transactions do not disturb each other, depending on the level. **Durable**: after the commit it survives a crash, thanks to the write-ahead log.

### What is MVCC?
Multi-version concurrency control. A change creates a new version of the row, and readers see the version that fits their snapshot. So readers and writers do not block each other. Old versions must be cleaned up (`VACUUM` in PostgreSQL), and a very long transaction prevents that.

### Optimistic or pessimistic locking?
Optimistic: no lock, but check the version when writing, and repeat on conflict. Good when conflicts are rare. Pessimistic: `SELECT … FOR UPDATE`, others wait. Good when conflicts are frequent and work is short.

### What is a deadlock in a database?
Two transactions each hold a row that the other needs. The database notices it and ends one with an error. Prevent it by always changing rows in the same order and with short transactions. The application must **repeat** the failed one.

### How do you test isolation?
Two connections with controlled steps: A reads, B reads, A writes, B writes, both commit, check the end state. Then a load test with 50 parallel buyers for 10 items: exactly 10 sales, stock 0, never below.

### How do transactions work across microservices?
There is no common one. A **saga** makes local transactions with an undo step for each. The **outbox** pattern stores the event in the same transaction as the data, and it is sent afterwards. Test: stop the service between the steps.

### What is two-phase commit?
A coordinator asks all databases to prepare and then to commit. Correct, but slow, and everybody waits if the coordinator fails.

### Tests roll back a transaction after each test. What is the disadvantage?
Fast and clean, but code that commits by itself or uses another connection does not see the data, and errors that appear only at commit are never found.

### What is a connection pool?
A set of open connections that is shared, because opening is expensive. If it is too small, requests wait. If it is too big, the database suffers. Under load watch the **waiting time for a connection**.

## Traps
- A network call inside an open transaction: locks stay as long as the other side needs.
- "Serializable solves everything": it needs retries in the application.
- Autocommit switched on without knowing it.

## Lead angle
Ask in each design review: "What happens if two people do this at the same moment, and what if we stop halfway?" These two questions find more serious defects than a hundred happy-path tests.
