---
title: Building blocks and trade-offs
priority: 1
jd: Microservices / distributed systems, Kafka / messaging, SQL / databases
---
## Keywords to say
stateless service · load balancer · cache-aside, TTL, stampede · replica, shard, consistent hashing · CAP, PACELC · quorum R + W > N · queue, topic, at least once, idempotent · dead letter queue · circuit breaker, backpressure · CDN, object store · leader election · outbox

## 30-second answer
Most systems consist of the same ten parts. A **load balancer** distributes, **stateless services** calculate, the **database** is the truth. A **cache** takes load off reading, **replicas** too, while **shards** distribute writing. A **queue** separates what can happen later and absorbs peaks. **Object store and CDN** deliver large files. For each part I know the reason, the price and the way it fails: a cache can be stale, a replica lags, a shard can be hot, and a queue delivers twice.

## Learn
### Which part for which problem?
{{diagram: blocks}}

| Problem | Part | Price |
|---|---|---|
| One server is not enough | load balancer, more instances | no state in the service |
| Same data read very often | cache | stale values, stampede |
| Many reads | read replicas | lag: own change not visible at once |
| Many writes, much data | shards | no joins across, moving data |
| Peaks, slow work | queue and workers | delay, duplicates, order |
| Large files | object store, CDN | invalidation |
| Dependency fails | time limit, retry with jitter, circuit breaker | more complex behaviour |

### Consistent hashing
With `hash(key) % n` almost all keys move when a server is added. On a **ring** only those move that belong to the new one.

{{code: ring.py#ring}}

{{code: ring.py#check}}

### Cache-aside with protection against a stampede
If a popular entry expires, a thousand requests would ask the database at once. Here only one does.

{{code: cache_aside.py#cache}}

## Interview questions
### Cache-aside, write-through, write-back: what is the difference?
**Aside**: the service reads from the cache, otherwise from the database, and then fills the cache. Write-through: writes go through the cache into the database, always fresh, slower. Write-back: first only into the cache, quick, with a risk of loss.

### What does the CAP theorem say, in one sentence?
If the network between nodes is broken, you must choose: answer with possibly old data (availability), or refuse (consistency). PACELC adds: even **without** a fault you choose between latency and consistency.

### What does R + W > N mean?
N copies, W confirm a write, R are asked when reading. If the sum is greater than N, at least one node asked has the newest value. Example 3, 2, 2.

### SQL or NoSQL?
SQL: relations, transactions, flexible queries. NoSQL: known access by key, very large amounts, flexible fields. Start with SQL if nothing speaks against it.

### How do you choose a shard key?
Evenly distributed, contained in most queries, hardly ever changes. The customer number is often good, the date bad since all new writes hit one shard. A very large customer needs an own solution.

### Queue or topic?
Queue: each message is processed by **one** worker. Topic: every group of subscribers gets its own copy. Kafka offers both through consumer groups.

### At most once, at least once, exactly once?
At most once can lose. At least once can deliver twice, and that is the usual one. "Exactly once" is achieved in effect: at least once plus **idempotent** processing with a key.

### What is the outbox pattern?
Save the change and the message in the **same** database transaction. A separate process sends the messages. So there is never an order without an event.

### What does a circuit breaker do?
After many errors it no longer calls the dependency for a while and answers at once with a substitute. After a pause it tries with a few requests.

### What is backpressure?
The receiver tells the sender to slow down, or the entrance refuses with 429. Without it queues grow until memory is full and everything is late.

### How does leader election work?
A majority agrees on one node for a limited time (lease), usually by Raft, for example in etcd. A number that rises with each election (fencing token) prevents an old leader from still writing.

### Horizontal or vertical?
Vertical: a bigger machine, simple, limited. Horizontal: more machines, needs state outside. Databases are often scaled vertically first.

### How do you test these parts?
Cache: hit rate, expiry, failure under load. Replica: read directly after writing. Shard: distribution of real keys. Queue: duplicates, order, poison message, worker killed in the middle. Circuit breaker: slow dependency, not only a dead one.

## Traps
- "Cache" as an answer to slow writes.
- Retry without a limit and without jitter: turns a small failure into a big one.
- Forgetting that the load balancer itself can fail.

## Lead angle
Make a table of these parts for your own product: known failure, test that covers it, alarm that reports it. The empty cells are your resilience plan.
