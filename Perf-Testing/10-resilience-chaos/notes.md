---
title: Resilience and chaos testing
priority: 2
jd: Chaos / resilience testing, Microservices / distributed systems
---
## Keywords to say
steady state · hypothesis · blast radius · abort condition · timeout · retry with backoff and jitter · circuit breaker · bulkhead · graceful degradation · failover · RTO and RPO · game day

## 30-second answer
Resilience testing asks what users feel when a part **fails**. Chaos engineering does it as an experiment: define the steady state in numbers, state a hypothesis ("if one node dies, errors stay under 0.1%"), inject one fault with a small **blast radius**, watch, and stop at once if a limit is crossed. The faults I start with are a killed instance, a **slow** dependency, a lost network link and a full disk. Slow is usually worse than dead.

## Learn
### The experiment, step by step
1. **Steady state:** 300 orders a second, p95 under 300 ms, errors under 0.1%.
2. **Hypothesis:** "Killing one of four servers keeps errors under 0.1%, and p95 returns to normal within 60 s."
3. **Blast radius:** one server, test environment first, business hours, team present.
4. **Abort condition:** errors above 2% for 30 s stops it automatically.
5. **Inject** one fault under realistic load.
6. **Learn:** was the hypothesis right? Did the alert fire? How long did it take to recover?
7. **Fix, repeat, automate.**

### Faults worth injecting
| Fault | Question it answers | Simple way |
|---|---|---|
| Kill a process or pod | Is there a single point of failure? | `kill -9`, `kubectl delete pod` |
| Added latency on a dependency | Are there timeouts? | `tc qdisc add dev eth0 root netem delay 300ms` |
| Packet loss | Do retries help or make it worse? | `tc … netem loss 5%` |
| Dependency returns errors | Does the circuit breaker open? | Stub or service mesh rule |
| Full disk, no memory | Does it fail cleanly? | Fill a volume, set a memory limit |
| Clock change | Do tokens and schedules survive? | Test host only |
| Zone or region loss | Is failover real? | Block traffic to a zone |

### Protection patterns
| Pattern | What it does | Mistake |
|---|---|---|
| Timeout | Stops endless waiting | Longer than the caller's timeout |
| Retry + backoff + jitter | Survives short faults | Retrying everything at once, which multiplies the load |
| Circuit breaker | Stops calling a broken service, tests it later | Never tested in the open state |
| Bulkhead | Separate pools, so one failure stays local | One shared pool |
| Rate limit, load shedding | Rejects early to stay alive | No clear message to the client |
| Fallback | Old or partial data | Fallback that needs the failed service |

{{code: resilience.py#breaker}}

### Retry storms, with numbers
Three layers that each try 3 times turn 1 user request into 3 × 3 × 3 = **27** calls on the last service, exactly when it is weakest. Retry in **one** layer, with a limit such as 10% extra traffic.

### RTO and RPO
**RTO** is how long recovery may take. **RPO** is how much data may be lost, in time. A test proves both: restore the backup, measure the minutes, count the missing records.

## Interview questions
### What is chaos engineering? Is it breaking things at random?
No. It is a controlled experiment with a hypothesis, a small blast radius and a stop condition. Random damage without a hypothesis teaches little and frightens everyone.

### How would you test failover?
Under realistic load, kill the primary. Measure errors, time to recovery, data lost and duplicated, whether alerts fired, and then test the way **back**. Many systems fail over well and break when the old primary returns.

### How do you test what happens when a dependency is slow?
Add delay with a proxy or `tc`, from 100 ms up to beyond the timeout. Watch threads and pools of the caller. Without a proper timeout, each waiting request holds a thread until none are left, and a slow **optional** service takes down the whole site.

### How does a circuit breaker work?
Closed: calls pass and failures are counted. After a limit it opens: calls fail at once, protecting both sides. After a pause it is half-open: one trial call decides between closing and opening again. I test all three states and the changes between them.

### Why add jitter to retries?
Without it, all clients that failed together retry together, and create a new spike each time. Random delay spreads them. The usual form is a random value between 0 and min(limit, base × 2^attempt).

### What may be retried safely?
Reads, and writes that are **idempotent**, for example with an idempotency key that the server remembers. Retrying a payment without one can charge twice. Client errors such as 400 are not retried, because they will fail again. 429 and 503 are retried after the delay the server names.

### How do you run chaos tests in production?
Only after they pass in test. Then with 1% of traffic or one instance, in working hours, with the on-call team ready, an automatic stop, and an announced time. The value is that production has the real configuration, traffic and people.

### What is graceful degradation?
Losing a feature and not the site: recommendations missing, but purchase works. I list each dependency as critical or optional, then prove for each optional one that the main journey still works without it.

### How do you test disaster recovery?
Restore for real, at least twice a year. Time each step, compare with RTO, compare data with RPO, and let someone who did not write the runbook follow it. A backup that has never been restored is only a hope.

### How do soak and resilience tests fit together?
I kill instances and restart services **during** a soak. Many faults appear only then: reconnect code that leaks, caches that fill unevenly, and queues that never drain.

## Traps
- Starting in production to look brave.
- Injecting several faults at once.
- Testing only "server dies", never "server is slow".
- No measurement of recovery time.

## Lead angle
Make a table of dependencies with three columns: critical or optional, expected behaviour when it is down, date last tested. The empty third column is your plan for the quarter, and it is an easy story for management to support.
