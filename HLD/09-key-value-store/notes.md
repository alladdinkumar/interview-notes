---
title: Distributed key-value store
priority: 2
jd: Microservices / distributed systems, SQL / databases
---
## Keywords to say
consistent hashing, virtual nodes · N copies, quorum W, R · vector clock, last write wins · hinted handoff · read repair, Merkle tree · gossip · LSM tree: log, memtable, SSTable, compaction, Bloom filter · tombstone · tunable consistency

## 30-second answer
The data are divided by **consistent hashing** and each key is stored on **N = 3** nodes. A write counts once **W** nodes confirm it, a read asks **R** nodes. With R + W > N I read the newest value, with smaller values it becomes faster but possibly stale. If a node is missing, another takes over its writes temporarily (**hinted handoff**), and differences are repaired when reading and by comparing **Merkle trees**. On a node an **LSM tree** writes: first the log, then memory, later sorted files. That is why writing is so quick.

## Learn
### Draw it
{{diagram: kv}}

1. **Client → coordinator.** "Any node can take the request."
2. **Ring.** "The key belongs to the next three nodes."
3. **Quorum.** "I wait for two of three."
4. **Inside a node.** "Log, memory, files."

### Quorum in code
{{code: quorum.py#store}}

{{code: quorum.py#check}}

### Inside a node: LSM tree
{{code: lsm.py#lsm}}

## Interview questions
### How do you choose N, R and W?
3, 2, 2: balance. W = 1, R = 1: fastest, can be stale. W = 3: safe, but one failed node stops writing. Let the application choose per call.

### Two clients write at the same time. Which wins?
**Last write wins**: simple, one is lost, depends on clocks. **Vector clocks**: recognise real conflicts and return both versions, the application merges. For counters and sets there are CRDTs, which merge by themselves.

### What does a vector clock do?
A counter per node. If all counters of A are ≤ those of B, B is newer. Otherwise the two arose independently: a conflict.

### How does a cluster notice that a node has failed?
Gossip: each tells some others at random what it knows, including heartbeats. No central place necessary.

### LSM tree or B-tree?
LSM: writes sequentially, very quick to write, reading may touch several files, compaction runs in the background. B-tree: reading fast and even, writing changes pages at random places. RocksDB and Cassandra: LSM. PostgreSQL and InnoDB: B-tree.

### What is a Bloom filter for?
Says "certainly not in this file" or "perhaps". Saves most of the unnecessary disk accesses.

### Why are deleted keys not simply removed?
Another node would bring them back at the repair. So a **tombstone** is written, which is removed only after a period (for example 10 days). Every node must be repaired within that time.

### What does the store do if the network is divided?
With quorum only the side with a majority answers (consistent). With smaller values both sides answer, and conflicts are resolved later (available).

### How would you test it?
Model: the same random operations against the store and a simple dictionary, compare. Jepsen style: parallel clients, cut the network, pause nodes, shift clocks, then check the history for contradictions. Performance: with data larger than memory, long enough that compaction starts, hot keys, one node lost during load.

## Traps
- "Quorum = strong consistency" in every case: failed writes and sloppy quorums break it.
- Performance test over ten minutes with an empty store: before the first compaction.
- Ignoring clock differences with last write wins.

## Lead angle
Ask about the **repair time** after the loss of a node, not only about throughput. While 2 TB are being copied, the cluster runs with less reserve, and this is exactly the state in which the peak load must be tested.
