---
title: Metrics and monitoring system
priority: 1
jd: Monitoring / observability, Performance / load testing
---
## Keywords to say
time series = name + labels · pull or push · agent, collector · time-series database, chunks, delta-of-delta · downsampling, retention · cardinality · histogram buckets, not averages · alert rule with `for` · burn rate · deduplicate, group, silence · who monitors the monitoring?

## 30-second answer
Agents collect values and hand them to **collectors**. A buffer such as Kafka absorbs peaks, then a **time-series database** stores them, divided by series and time, with strong compression. Old data are **reduced**: seconds for some days, minutes for months. A **rule engine** checks conditions every minute, and an **alert manager** groups, removes duplicates and notifies. The main risk is **cardinality**: a label such as the user number creates millions of series. For latency I store **histograms**, because percentiles cannot be averaged.

## Learn
### Requirements and numbers
10,000 machines × 500 values every 10 seconds = 500,000 values per second, 43 billion a day. With about 1.5 bytes per value compressed: 65 GB a day. Queries of the last hours below 1 second. Alarm at most 1 minute after the event.

### Draw it
{{diagram: metrics}}

1. **Services and machines → collectors.** "Pull: I notice at once if someone is missing."
2. **Buffer.** "The database may be down for ten minutes."
3. **Time-series database.** "Recent in memory, older in the object store."
4. **Query service → dashboards.**
5. **Rules → alerts → people.**

### The core in code
{{code: metrics.py#series}}

{{code: metrics.py#histogram}}

{{code: metrics.py#alert}}

## Interview questions
### Pull or push?
Pull (Prometheus): the collector knows its targets, sees failures, sets the pace. Push: for short jobs, behind firewalls, with very many devices. OpenTelemetry usually pushes to a collector.

### Why not a normal SQL database?
Enormous numbers of small writes, queries always over time ranges, deletion of whole periods. Time-series databases save time differences and value differences, often 1 to 2 bytes instead of 16.

### What is cardinality, and why is it dangerous?
Number of different label combinations. Method (5) × status (10) × service (100) = 5,000, fine. With user number: millions, memory runs out. Such details belong in logs or traces.

### How do you store latency?
Histogram: counters per bucket. They can be added over all machines, and percentiles are then calculated approximately. The average of p99 values of many machines is wrong.

### How do you avoid false alarms?
Condition must hold for some time (`for: 5m`), alarm on symptoms (errors, latency) instead of causes, burn rate of the error budget over a long and a short window, group related alarms, and each alarm has an instruction.

### Who monitors the monitoring?
A dead man's switch: an alarm that is **always** active, checked by an independent system. If it stops, monitoring has failed.

### How does downsampling work without lying?
Store minimum, maximum, sum and count per interval, not only the average. Otherwise peaks vanish. Merge histograms.

### Metrics, logs, traces: what for?
Metrics: that something is wrong. Traces: where. Logs: why. Connected by the trace ID.

### How would you test it?
Known input, for example a sine wave and exact counts, compare the output of the query. Late, double and out-of-order values. Counter reset on restart. Collector killed: gap or catch-up? Load by cardinality, not only by values per second. Alarm chain from end to end with an artificial fault each week. Clock differences.

## Traps
- Averages of percentiles.
- An alarm for every value above 80 per cent CPU.
- Retention without cost: say how much it needs.

## Lead angle
The same system is the base of your performance tests. If load generator and production use the same metric names and dashboards, a test result is immediately comparable with the real thing.
