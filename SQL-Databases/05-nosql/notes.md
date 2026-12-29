---
title: NoSQL databases
priority: 2
jd: SQL / databases, Microservices / distributed systems
---
## Keywords to say
key-value, document, wide column, graph, search, vector · model by the questions you ask · partition key, hot partition · replication lag · quorum: R + W > N · eventual consistency, read your own writes · CAP: during a partition choose C or A · cache-aside, TTL, stampede

## 30-second answer
NoSQL covers several kinds of stores: **key-value** such as Redis, **documents** such as MongoDB, **wide column** such as Cassandra, **graphs** such as Neo4j. They scale well and are flexible, and in return they give up some joins, transactions or immediate consistency. In SQL I model the data and then ask any question. In NoSQL I start with the **questions** and store the data to fit. For testing, the main topics are data that is **temporarily old**, uneven partitions, missing or extra fields because there is no fixed schema, and behaviour when a node fails.

## Learn
### Which kind for what?
| Kind | Examples | Good for | Watch in tests |
|---|---|---|---|
| Key-value | Redis, DynamoDB | cache, session, counter | expiry, eviction, lost data after restart |
| Document | MongoDB, Couchbase | product, profile | old document versions, missing fields |
| Wide column | Cassandra, HBase | many writes, time series | hot partitions, deleted rows (tombstones) |
| Graph | Neo4j | relations, fraud | deep queries |
| Search | Elasticsearch, OpenSearch | text, logs | delay until a document is found |
| Vector | pgvector, Milvus | similar meaning, RAG | quality of approximate results |

### Quorum in 20 lines
Three copies of each value. Write to W, read from R. If **R + W > N**, at least one read copy has the newest value.

{{code: quorum.py#quorum}}

### Cache-aside
{{code: quorum.py#cache}}

## Interview questions
### SQL or NoSQL: how do you choose?
SQL by default: transactions, joins, reports, clear rules. NoSQL if there is a concrete reason: very high write rate, simple access by key, changing structure, text search. Many systems use both.

### What does the CAP theorem say?
If the network between nodes is broken, a system must choose: refuse some requests (**consistent**), or answer with possibly old data (**available**). Without a failure there is no such choice, only the one between latency and consistency.

### What is eventual consistency, and how do you test it?
All copies become equal some time after the last write. Test: write, then poll with a deadline, and record how long it takes. Check the important cases "I see my own change at once" and "values do not jump back". Never use a fixed sleep.

### What is a hot partition?
One key receives most of the load, for example today's date as the partition key. Load tests with random customers do not show it. Use a realistic, uneven distribution.

### How do you find documents in MongoDB?
`db.orders.find({status: "paid", total: {$gt: 500}}, {_id: 0, total: 1}).sort({total: -1})`. Groups: `aggregate([{$match: …}, {$group: {_id: "$city", n: {$sum: 1}}}])`. Plan: `.explain("executionStats")`, where `COLLSCAN` means a full scan.

### Embed or reference documents?
Embed what is read together and stays small, such as order lines. Reference what grows without limit or is shared.

### What do you test in a cache?
First call fills, second hits. A change is visible after deletion or expiry. The system still works, slower, when the cache is down. Many requests at expiry do not all hit the database (**stampede**).

### Redis: is data safe?
It lives in memory. Snapshots lose the last minutes, the append-only file about one second by default. Replication is asynchronous, so a failover can lose confirmed writes. Fine for a cache, to be checked for anything else.

### How do you test a schema change without a schema?
Old documents stay as they are. So the code must read **all versions**. Keep a sample of each old version in the test data, and run a job that counts documents per version.

### What are tombstones?
In Cassandra a deletion is written as a marker and removed later. Many deletions make reads slow. A test that writes and deletes a lot shows it.

## Traps
- "NoSQL has no transactions": MongoDB and DynamoDB have them, with limits.
- "NoSQL is faster": for a certain access pattern, yes.
- Tests against one node, production with a cluster: replication lag never appears.

## Lead angle
Ask the architects for a table with data, store, **allowed age** and what the user sees during a failure. Without the allowed age nobody can test consistency, because nobody knows what is wrong.
