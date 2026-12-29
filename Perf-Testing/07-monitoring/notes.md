---
title: Monitoring during tests: Grafana, Prometheus, APM
priority: 1
jd: Monitoring / observability
---
## Keywords to say
metrics, logs and traces · RED and USE · golden signals · Prometheus scrape · rate and histogram_quantile · Grafana dashboard · distributed tracing · APM · correlation ID · OpenTelemetry · alert on symptoms

## 30-second answer
A load test without monitoring tells me **that** it is slow. Monitoring tells me **why**. I watch four layers at the same time: load generator, application, database, and infrastructure. **Metrics** show when and where, **traces** show which step of a request is slow, **logs** show the detail. I line everything up on one timeline and look for what changed **first**.

## Learn
{{diagram: observability}}

The picture shows one main path for each signal. In practice the application, the database and the servers each send all three.

### Three signals
| Signal | Good for | Example tool |
|---|---|---|
| Metrics | Trends, alerts, cheap for a long time | Prometheus, CloudWatch |
| Traces | Where time goes inside one request | Jaeger, Tempo, APM tools |
| Logs | Exact error and context | Loki, Elasticsearch, Splunk |

**OpenTelemetry** is the common standard for producing all three. A **correlation or trace ID** in every request joins them, so my load script sends one.

### Golden signals
Latency, traffic, errors, saturation. RED covers the first three for services, USE covers resources.

### Dashboard for a load test, top to bottom
1. **Load:** planned and achieved rate, active users, errors.
2. **Response:** p50, p95, p99 for each key action.
3. **Application:** CPU, memory, garbage collection pauses, threads, connection pool in use and **waiting**.
4. **Database:** queries per second, slow queries, locks, cache hit ratio, connections.
5. **Machine:** CPU with run queue, disk latency, network, retransmissions.
6. **Dependencies:** latency and errors of each downstream call.

### Prometheus queries to know
```text
Requests per second        sum(rate(http_requests_total[1m]))
Error percentage           100 * sum(rate(http_requests_total{status=~"5.."}[1m])) / sum(rate(http_requests_total[1m]))
p95 over all servers       histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[1m])))
CPU busy per machine       100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[1m])))
```
Note the order in the third: **sum the buckets, then take the percentile**. Taking percentiles first and averaging them is wrong.

## Interview questions
### What do you monitor during a performance test?
Give the six layers above. Then say what you do with it: "I look for the first metric that bends when latency starts to rise. If the connection pool starts waiting at minute 12 and CPU stays at 40%, the pool or the database is the limit, not the CPU."

### Difference between monitoring and observability?
Monitoring checks known questions: is the error rate above 1%? Observability is being able to ask new questions from outside without a new release: why are only these customers slow? Rich traces and labels make it possible.

### How do APM tools help performance testing?
Dynatrace, New Relic, Datadog and AppDynamics trace every tier automatically: slowest transactions, database calls for each, time in external services, method hot spots. That turns "checkout is slow" into "this query runs 120 times per checkout". I tag load-test traffic so it can be filtered.

### What is distributed tracing?
Each request receives a trace ID passed from service to service. Every piece of work is a **span** with start, duration and parent. The waterfall shows which service, and whether calls run one after another when they could run in parallel. To limit cost, traces are sampled, and it is best to keep the slow and failed ones.

### How does Prometheus work?
It **pulls** metrics from HTTP endpoints at intervals, commonly 15 or 30 s, stores time series identified by name and labels, and offers a query language. Alertmanager handles alerts. Short jobs, such as a load generator, push results through remote write or a gateway. Beware of labels with many values, such as user ID, because each value creates a new series.

### Counter, gauge, histogram: explain.
A counter only goes up: requests, errors. Use `rate()`. A gauge goes both ways: memory, queue length. A histogram counts values into buckets, which allows percentiles across servers.

### The dashboard shows a flat p95 but users see spikes. Why?
Resolution. A 1-minute average hides a 3-second freeze, and a 5-minute rate window hides more. Look at p99 and maximum, shorten the interval during the test, and split by server. Bucket borders also limit accuracy.

### Which alerts would you set?
On symptoms users feel: error rate, p95 above target, failed synthetic journey, and how fast the error budget is being used. Causes such as CPU go on dashboards, not to a phone at night. Every alert needs an owner and a first action.

### How do you correlate a slow request in the load test with the server?
The script sends a trace ID header and logs it for slow responses. I search that ID in the tracing tool, open the waterfall, find the longest span, and read its logs. This takes minutes and not hours.

### Does monitoring itself affect the results?
Yes, usually 1 to 5%, more with full tracing or debug logs. I use the same monitoring as in production, keep it equal between runs, and measure the overhead once by switching it off.

## Traps
- Looking only at the load tool's report.
- Dashboards with 60 graphs. Start with ten that answer a question.
- Clocks that are not synchronised between machines.
- Alerts on CPU instead of on what users feel.

## Lead angle
Use the same dashboard for load tests and production. Then the numbers mean the same thing to everybody, on-call engineers learn it before an incident, and gaps in monitoring are found during tests.
