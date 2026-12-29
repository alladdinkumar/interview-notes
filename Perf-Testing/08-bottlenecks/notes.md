---
title: Finding bottlenecks
priority: 1
jd: Performance / load testing, Monitoring / observability
---
## Keywords to say
saturation point · first resource to saturate · connection pool · lock contention · garbage collection · N+1 query · thread dump · flame graph · queueing · one change at a time · Amdahl's Law

## 30-second answer
I find the **first** thing that saturates, because everything after it is a symptom. I raise load in steps until throughput stops growing. Then I check each layer for use, queue and errors, starting with the generator itself. I form one theory, prove it with a profile, a thread dump or a query plan, change **one** thing, and run again. When one bottleneck is fixed, the next appears, so I stop when the target is met.

## Learn
### Reading the shape
| Throughput | Latency | CPU | Likely cause |
|---|---|---|---|
| Flat | Rising | High on app | Computation, serialisation, garbage collection |
| Flat | Rising | **Low everywhere** | Waiting: pool, lock, thread limit, slow dependency |
| Flat | Rising | High on database | Missing index, too many queries |
| Falling | Rising fast | High | Overload: retries, thrashing, garbage collection |
| Flat | **Flat** | Low | The generator or a rate limit |
| Normal, with spikes | Periodic | Periodic | Garbage collection, checkpoint, scheduled job |

### Decision tree
{{diagram: tree}}

### Tools by layer
| Layer | Look at | Command or tool |
|---|---|---|
| Generator | CPU, ports, achieved rate | `top`, `ss -s` |
| CPU | Hot functions | `perf`, async-profiler, `py-spy`, flame graph |
| Threads | Blocked or waiting | `jstack`, `jcmd <pid> Thread.print` |
| Memory | Heap after collection, pauses | GC log, `jstat -gcutil`, heap dump |
| Database | Slow queries, plans, locks | `EXPLAIN ANALYZE`, `pg_stat_statements` |
| Disk | Latency, queue | `iostat -xz 1` |
| Network | Retransmits, latency | `ss -ti`, `sar -n DEV 1`, Wireshark |

### JVM in one minute
Objects start in the **young** generation. Most die there, and collection is quick. Survivors move to the **old** generation, whose collection costs more. If the heap **after** each collection keeps rising, that is a leak. Main settings: `-Xms` and `-Xmx` (set them equal on servers), and the collector: G1 is the default, ZGC gives very short pauses.

### Thread states in a dump
`RUNNABLE` running or ready, `BLOCKED` waiting for a lock, `WAITING` and `TIMED_WAITING` parked, for a pool or sleep. Take **three dumps, ten seconds apart**. Threads at the same line in all three are your answer.

## Interview questions
### Throughput is flat while response time climbs. What is happening?
A resource is saturated, and extra requests wait in a queue. I check the CPU first. If it is low, the limit is something you wait for: connection pool, lock, thread pool, or a downstream service. In the practice server of these notes, a pool of 4 connections at 20 ms each stops at about 195 a second with an idle CPU.

### How do you know the load generator is not the bottleneck?
Watch its CPU (stay under about 70 to 80%), memory, network and open ports. Compare planned with achieved rate. Run the same total load from two machines: if the results improve, it was the generator. Also test against a trivial endpoint to learn the generator's own maximum.

### CPU is low but the system is slow. Where do you look?
Waiting. Thread dump: many threads waiting for a connection means the pool. Many blocked on one object means a lock. Many in socket read means a slow dependency. Then disk latency and network retransmissions.

### CPU is at 100%. What do you do?
See whether it is user, system, or I/O wait time. Profile for 30 seconds and open the flame graph: the widest boxes show where the time goes. Common causes are JSON handling, regular expressions, logging, encryption, and garbage collection. System time points to many small calls or context switches.

### How do you find a memory leak?
Run a soak at steady load. Plot memory **after garbage collection**: a sawtooth with a flat base is healthy, a rising base is a leak. Take two heap dumps an hour apart, compare which class grows, and follow who holds the references. The usual suspects are caches without a limit, listeners never removed, thread-local values, and unclosed resources.

### The database is slow. How do you investigate?
Top queries by **total time**, not by single time: a 5 ms query run 200 times per page is worse than a 500 ms report. Then the plan with `EXPLAIN ANALYZE`: full scans, wrong row estimates. Then locks and waits, connections, and cache hit ratio. Fixes in order: index, better query, fewer queries (N+1), caching, and only then larger hardware.

### What is the N+1 problem?
One query for the list, then one more for each item: 1 + N. With 5 rows in a test database it is invisible, with 500 it takes seconds. I detect it by counting queries per request, and I put that count in a test.

### How do you size a connection pool?
Little's Law: queries per second × average query time. 400 a second at 20 ms needs 8 connections, plus room, perhaps 15. Bigger is not better: too many connections make the database switch and lock more. Add up over all application servers.

### Garbage collection causes spikes. What do you do?
Confirm by matching pause times in the log with latency spikes. Reduce allocation first, found with a profiler. Then heap size and collector: G1 with a pause goal, or ZGC when tail latency matters most. After each change, compare p99.

### Errors begin after 500 users. How do you approach it?
Which errors? Refused connections mean a listen queue or port limit. Timeouts mean saturation. 503 means a load balancer or limit. 500 needs the log. "Too many open files" is a limit setting. A round number such as 500 or 1,000 often points to a **configured** limit.

### Different servers show different results. Why?
Uneven balancing: sticky sessions, long-lived connections, or a few heavy customers on one node. Or the nodes are not equal: version, configuration, noisy neighbour, cold cache. I compare request counts first, then resources per request.

### The first run is always slower. Why?
Cold caches, connection creation, just-in-time compilation, lazy loading, DNS. I warm up for some minutes and exclude that time. I also report the cold behaviour separately, because it is what users meet after each deployment.

### Adding a second server gave only 20% more throughput. Why?
The bottleneck is shared: database, lock, message queue, or a serial section. Amdahl's Law: if 50% of the work is serial, even endless servers only double the speed. I find what is shared and scale or remove that.

### How do you prioritise several bottlenecks?
In the order they limit the business target: first the one that saturates first on the most important journey. Then compare the gain with the effort. Fixing something that is not the current limit gives nothing measurable.

## Traps
- Naming the most visible thing (CPU) and not the first thing that saturated.
- "Add more servers" before finding the cause.
- Several changes between runs.
- Forgetting that fixing one limit moves the load to the next.

## Lead angle
Report bottlenecks in one shape: *evidence → cause → fix → gain → cost*. "Pool waits begin at 190 a second (graph). Each order holds a connection during a 15 ms external call. Moving that call out of the transaction gives about four times the capacity, two days of work."
