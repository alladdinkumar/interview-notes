---
title: Metrics, percentiles and coordinated omission
priority: 1
jd: Performance / load testing, Quality metrics / release gates
---
## Keywords to say
p50 · p95 · p99 · tail latency · throughput · error rate · saturation · histogram · coordinated omission · standard deviation · confidence · warm-up · USE method · RED method

## 30-second answer
I report **throughput, percentiles and errors together**, because each one alone can mislead. An average hides the slow users. p95 means 95% of requests were this fast **or faster**, so 1 in 20 was slower. I never average percentiles from several machines, and I watch for **coordinated omission**: a tool that waits for a slow server stops sending, so the worst moments are never measured.

## Learn
### The metrics
| Metric | Meaning | Remember |
|---|---|---|
| Latency or response time | Time for one request | Say where it is measured: client or server |
| Throughput | Completed work per second | Count successes, not attempts |
| Error rate | Failed ÷ all | Errors are often **fast** and improve the average |
| Concurrency | Requests in flight | Linked to the others by Little's Law |
| Saturation | How full a resource is, and its queue | The queue tells more than the percentage |

**RED** for a service: rate, errors, duration. **USE** for a resource: utilisation, saturation, errors.

### Why the average lies
Nine requests take 100 ms and one takes 5,000 ms. Average = 590 ms, a time **nobody** experienced. Median = 100 ms. The slow user appears only in the high percentiles.

### Percentile, by hand
Sort, then take position *ceil(p ÷ 100 × n)*. For 20 values, p95 is the 19th.

{{code: percentiles.py#percentile}}

### Tails multiply
If a page makes 20 backend calls and each has a 1% chance of being slow, the chance that the page meets at least one slow call is 1 − 0.99^20 ≈ **18%**. This is why p99 matters even to typical users.

### Never average percentiles
| Server | Requests | p95 |
|---|---:|---:|
| A | 9,000 | 100 ms |
| B | 1,000 | 900 ms |

The average of the two p95 values is 500 ms, a number with no meaning. Merge the raw values or **histograms**, and then compute.

### Coordinated omission
A tester sends one request each 10 ms. The server freezes for 1 second. A waiting tool records **one** slow sample of 1,000 ms. In reality, 100 requests should have been sent, and they would have waited 1,000, 990, 980 ms and so on.

{{code: percentiles.py#omission}}

In this simulation the waiting tool reports p99 = 1 ms, and the honest number is 900 ms. **Cure:** use an arrival-rate (open) model, and measure from the **intended** start time.

## Interview questions
### What does the 95th percentile mean?
95% of requests finished in this time or less, and 5% took longer. With 1 million requests a day, 50,000 were slower than p95, so I always look at p99 and the maximum as well.

### Average, median, p95: which do you report, and why?
Median for the typical experience, p95 for the target, p99 for the tail, with throughput and errors beside them. The average is useful for capacity arithmetic such as Little's Law, but not for describing user experience.

### The average is fine but users complain. Why?
The average hides a group. I split by percentile, then by action, region, device, customer size and time. Usually a small share is very slow: customers with a lot of data, a cold cache, or one bad server. I also compare client-side times with server times, because the delay may be the network or the browser.

### What is throughput? How is it related to response time?
Work completed per second. While there is spare capacity, throughput rises with load and response time stays flat. At saturation throughput stops, and extra load only adds waiting time. So flat throughput with rising latency means a bottleneck has been reached.

### What is latency, and how is it different from bandwidth?
Latency is the delay for one item, bandwidth is how much can flow per second. More bandwidth does not shorten the distance: a request to another continent still needs over 100 ms for a round trip. Small API calls suffer from latency, large downloads from bandwidth.

### What is coordinated omission?
The load tool and the server slow down **together**, so the slow period has too few samples and percentiles look good. It happens with closed models and no fixed rate. I use arrival-rate executors, or a tool that corrects for it, and compare the planned and achieved request counts.

### How do you combine percentiles from ten load generators?
Not by averaging. Merge raw data or histograms with the same buckets, such as HdrHistogram or Prometheus histograms, and compute the percentile from the merged counts.

### How do you compare two test runs?
Same script, data, environment and duration, warm-up removed. Compare throughput first, because latency at different loads is not comparable. Then compare medians of p95 from at least three runs each. If the difference is smaller than the variation between equal runs, I call it noise.

### How many samples does a percentile need?
At least 10 samples beyond it, better 100. p99 means 1 in 100, so 1,000 requests give only 10 slow ones, a rough estimate. For a stable p99.9 I want 100,000 or more.

### What do you see in the JMeter summary report?
Samples, average, minimum, maximum, standard deviation, error percentage, throughput, and kilobytes per second. Aggregate Report adds median, 90, 95 and 99%. A standard deviation larger than the average means a long tail, so look at the distribution.

### Which metrics do you watch on the server?
For each resource use USE: CPU use and run queue, memory and paging, disk queue and latency, network drops, connection pool use and waiting. For each service use RED. Then garbage collection pauses and slow queries.

### Is high CPU bad?
Not by itself. 85% with short queues and good latency is an efficient machine. The signal is **waiting**: a growing run queue and rising latency. For user-facing services I plan for about 60 to 70% at peak, so there is room for a failed server and a spike.

## Traps
- "p95 is 200 ms, so 95% of **users** are happy." It is requests, not users. One user makes many.
- Averaging percentiles across time windows in a dashboard.
- Including the warm-up and ramp in the results.
- Celebrating low latency while errors are high.

## Lead angle
Ask one question about any performance report: "How many requests did you plan to send, and how many were sent?" If they differ, the system or the generator was saturated, and the percentiles are too kind.
