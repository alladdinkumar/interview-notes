---
title: Kafka and testing event-driven systems
priority: 2
jd: Kafka / messaging, Microservices / distributed systems, Test case design
---
## Keywords to say
topic, partition, offset · same key, same partition, order **per partition** · consumer group: one partition, one consumer · lag · rebalance · at most once, **at least once**, exactly once · commit after processing · idempotent consumer · dead letter topic, poison message · `acks=all`, `min.insync.replicas`, ISR · schema registry · wait for the event, never `sleep`

## 30-second answer
Kafka is a log: producers append at the end, each consumer remembers how far it has read, the **offset**. A topic is divided into **partitions**. Order is guaranteed only within one, so everything about one customer gets the same **key**. Within a **group** each partition belongs to one consumer, and so the number of partitions limits how far I can scale. Usually delivery is **at least once**: if a consumer dies between processing and commit, the message comes again. Therefore I always test **duplicates**, wrong order, broken messages, and a restart in the middle. And I measure **lag**, since a growing lag is the first sign of overload.

## Learn
### Kafka as a small model
Enough to explain every basic question, and it runs:

{{code: kafka_model.py#log}}

{{code: kafka_model.py#consumer}}

{{code: kafka_model.py#checks}}

### What do I test?
| Risk | Test | Expected |
|---|---|---|
| Duplicate | send the same event twice | effect only once |
| Order | "cancelled" before "created" | defined, no crash |
| Broken message | invalid content | goes to the dead letter topic, the rest continues |
| Restart | stop the consumer while it works | nothing lost |
| Rebalance | start a second consumer under load | no gaps, short pause |
| New format | old consumer reads a new event | additional field is ignored |
| Overload | produce faster than consuming | lag grows, alarm, then it recovers |
| Broker fails | stop one of three | with `acks=all` nothing lost |

### Against a real broker
Only the syntax was checked here, as it needs Docker.

{{code: real_broker.py}}

## Interview questions
### What are topic, partition and offset?
Topic: name of the stream. Partition: one ordered log. Offset: number of the message in it.

### What happens with more consumers than partitions?
The surplus ones do nothing. They are only a reserve.

### How do you guarantee order?
Same key for everything that belongs together. Increasing the number of partitions later changes the assignment, so think about it before. Order across the whole topic exists only with one partition.

### At most once, at least once, exactly once?
Commit **before** processing: at most once, may lose. Commit **after**: at least once, may repeat. Exactly once: transactions within Kafka, from topic to topic. As soon as a database or an e-mail is involved, you need an **idempotent** consumer.

### What does the idempotent producer do?
Each message carries a producer ID and a number. If the producer repeats after a network error, the broker recognises the duplicate. This does **not** help against duplicates on the consumer side.

### What do `acks=all` and `min.insync.replicas=2` mean together?
The write counts only when all replicas that are up to date have it, and there must be at least two. With three copies, one broker may fail without data loss or a stop.

### What is a rebalance? Why is it feared?
Partitions are redistributed when members come or go. With the old method the whole group stood still. The newer one, decided by the broker and ready since version 4.0, moves only the affected partitions. Frequent cause: processing takes longer than `max.poll.interval.ms`, and the member is thrown out.

### Lag is growing. How do you proceed?
First: is more coming in, or is less being processed? Then per partition: only one grows → unequal keys (hot partition). All grow → consumer too slow: check the database, batch size, rebalances. More consumers help only up to the number of partitions.

### What is a poison message?
One that fails every time and blocks the partition. A few retries, then into the dead letter topic with the reason, alarm, and a way to play it back.

### How do you test asynchronously without `sleep`?
Unique ID in the event, then wait for the effect with a time limit. In the test a group ID of its own, so that runs do not take each other's messages.

### How do you prove that something does **not** happen?
Send a marker event behind it on the same key. When the marker has been processed, the one before it has been too. This is better than waiting for 10 seconds.

### How do you test the performance of Kafka?
`kafka-producer-perf-test.sh` for the raw limit. Then end to end: write the time into the event, measure at the consumer, p99. Keep message size, number of keys, `acks`, compression, replication like in production.

### What is log compaction?
Keeps only the last value for each key. Good for states. Normally old messages are deleted after time or size.

### Kafka or RabbitMQ or SQS?
Kafka: log, many readers, replay, high throughput. RabbitMQ: queue with routing, message is gone after confirmation. SQS: queue as a service. Since version 4.2 Kafka itself offers queue behaviour with **share groups**.

### What does ZooKeeper do in Kafka?
Nothing any longer: version 4.0 removed it. The brokers manage the metadata themselves (KRaft).

### Why a schema registry?
Producers and consumers change separately. The registry refuses incompatible formats. *Backward* compatible: new consumers can read old data. Check that in the pipeline before the merge.

## Traps
- "Kafka guarantees order", without "per partition".
- "Exactly once" as an answer without saying up to where.
- Test topics shared between parallel runs.

## Lead angle
For a team with events, propose three levels: consumer logic as a unit test without a broker (duplicates, order), one integration test with a broker in a container, and contract checks of the format in the pipeline. Few end-to-end tests. That is quick and finds most errors.
