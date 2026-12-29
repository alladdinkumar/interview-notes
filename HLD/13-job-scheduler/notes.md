---
title: Job scheduler
priority: 2
jd: Microservices / distributed systems, Kafka / messaging
---
## Keywords to say
due jobs by index on time · `FOR UPDATE SKIP LOCKED` · lease and heartbeat · at least once + idempotent · fencing token · retry with backoff, dead letter · cron, time zone, daylight saving · missed runs: catch up or skip · partition by time and shard · priority, fairness

## 30-second answer
Jobs lie in a table with the **time of the next run**, indexed. Schedulers regularly fetch those that are due and put them into a **queue**, workers carry them out. So that no job is taken twice, a worker reserves it with a **lease**, which it renews by heartbeat. If the worker dies, the lease expires and another takes over. This means **at least once**, so jobs must be **idempotent**. A **fencing token** prevents a worker that was only slow from writing afterwards. Failed jobs are repeated with growing distance and finally land in the dead letter queue.

## Learn
### Requirements and numbers
One-time and repeated jobs, history, retry, cancel. 10 million a day are 120 per second, but at full hours a hundred times as many. Start at most 5 seconds late.

### Draw it
{{diagram: scheduler}}

1. **API → table.** "Next run is a column with an index."
2. **Schedulers.** "Several, each responsible for some shards."
3. **Queue.** "Separates finding from executing."
4. **Workers.** "Lease, heartbeat, result."
5. **Dashed line back.** "Lease expired: again."

### The core in code
{{code: scheduler.py#jobs}}

{{code: scheduler.py#check}}

### The same in PostgreSQL
```sql
-- not run here: needs PostgreSQL
UPDATE jobs SET state = 'running', lease_until = now() + interval '30 seconds', token = token + 1
WHERE id IN (SELECT id FROM jobs
             WHERE next_run <= now() AND (state = 'waiting' OR lease_until < now())
             ORDER BY next_run LIMIT 100
             FOR UPDATE SKIP LOCKED)          -- others skip what I am just taking
RETURNING id, token, payload;
```

## Interview questions
### How do you find due jobs quickly?
Index on `next_run`, small packages, shards. For very short times in addition a priority queue or timing wheel in memory for the next minute.

### How do you prevent two workers from doing the same job?
Lease with atomic reservation. It does not prevent it entirely: a worker can pause (garbage collection) and wake after its lease. So fencing token plus idempotency.

### What is a fencing token?
A number that increases with each reservation. The target accepts a write only with a number at least as high as the highest seen. The old worker is refused.

### The scheduler was down for two hours. What happens with the missed runs?
Decide per job: catch up all (billing), only once (synchronisation), or skip (reminder).

### What about daylight saving time?
A job at 02:30 does not exist on one day and exists twice on another. Store rule **and** time zone, calculate the next run in UTC, and define the behaviour. Test both days.

### Everybody chooses midnight. What do you do?
Spread by a hash of the job number within a few minutes, if the customer allows it. Increase workers in advance.

### How do you handle long jobs?
Extend the lease by heartbeat, save intermediate states, allow cancellation, a maximum time, own queue so that short ones do not wait.

### How do you make dependent jobs?
As a graph without cycles: start when all predecessors are finished. That is what Airflow does.

### How would you test it?
**Clock injected** so that a month runs in a second. Kill workers at each step and check: every job at least once, effect exactly once. 10,000 jobs with the same time. Two schedulers at once. Time changes, leap day, end of month. Slow database. Measure the delay between planned and real start at p99.

## Traps
- One scheduler without a substitute.
- Leases without a fencing token.
- `sleep(60)` in a loop: drifts and misses the minute.

## Lead angle
Name the **silent failure**: a job that does not run reports no error. So each important job needs an expected time, and an alarm if it has not finished by then.
