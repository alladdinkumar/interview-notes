---
title: Capacity planning and scalability
priority: 2
jd: Performance / load testing, AWS
---
## Keywords to say
headroom · peak factor · horizontal and vertical scaling · autoscaling · N+1 redundancy · Universal Scalability Law · cost per transaction · forecast · saturation knee · stateless

## 30-second answer
Capacity planning answers "how much do we need, and when?". I measure what **one** unit can do while still meeting the latency target, not its maximum. I forecast the peak from history and business plans, and add headroom for a failed node and a spike. Then I test the scaled system, because it is never perfectly linear, and turn the result into a cost.

## Learn
### Worked example
- Today's peak: 1,200 requests a second. Growth 60% a year. Sale day is 2.5 times a normal peak.
- Forecast: 1,200 × 1.6 × 2.5 = **4,800 a second**.
- One server meets p95 under 300 ms up to 500 a second. Its maximum is 700, but there it is too slow.
- Plan for 70% use: 500 × 0.7 = 350 a second for each server.
- 4,800 ÷ 350 = 13.7, so **14 servers**, plus 1 for failure and 1 for deployment = **16**.

{{code: capacity.py#plan}}

### Why adding servers helps less and less
The **Universal Scalability Law** has two losses: **contention** (waiting for something shared) and **coherency** (everyone talking to everyone). With 5% contention and 0.1% coherency:

| Servers | Ideal | Real | Efficiency |
|---:|---:|---:|---:|
| 1 | 1 | 1.0 | 100% |
| 8 | 8 | 5.7 | 71% |
| 16 | 16 | 8.0 | 50% |
| 32 | 32 | 9.0 | 28% |
| 64 | 64 | 7.8 | 12% |

After about 31 servers, adding more makes it **slower**.

### Vertical or horizontal
| | Vertical: a bigger machine | Horizontal: more machines |
|---|---|---|
| Effort | None in code | Needs stateless services |
| Limit | Largest machine | Shared parts, such as the database |
| Failure | Everything stops | One share is lost |
| Good for | Databases, quick fix | Web and API servers |

### Autoscaling: what to test
Reaction time (metric delay + decision + start + warm-up, often 2 to 5 minutes), the right signal (queue length or request rate is often better than CPU), limits, scale **in** without dropping requests, and whether the database survives the extra connections.

## Interview questions
### How do you do capacity planning from test results?
Find the knee for one unit at the latency target. Test two or three sizes to learn the real scaling curve. Forecast the peak with the business. Add headroom and redundancy. Check at full size, or in production with a controlled ramp. Repeat each quarter, because code and data change.

### How do you test scalability?
Same workload per unit, growing size: 1, 2, 4, 8 servers with 1, 2, 4, 8 times the load. Plot throughput and latency. If latency stays flat it scales. Where the line bends, look for the shared resource.

### Horizontal versus vertical scaling?
Use the table. In practice both: scale stateless services out, and scale the database up first, then add replicas, and shard last, because sharding is the most expensive to live with.

### How much headroom do you keep?
Enough to lose one zone at peak. With three zones, each must carry half of the total after one fails, so normal use must stay under about 66%. Add time for autoscaling to react. For user-facing services I plan 60 to 70% at peak.

### Autoscaling is on. Do we still need capacity tests?
Yes. Autoscaling cannot fix a database limit, a connection pool or a third-party quota, and it reacts in minutes while a spike takes seconds. The test proves the trigger, the speed, the maximum and the cost.

### How do you prepare for a big sale event?
Forecast with marketing, load test at 1.5 times that, scale up **before** the start, warm the caches, agree on features to switch off, confirm limits with third parties, freeze changes, rehearse the runbook, and staff the event. Afterwards compare the forecast with reality.

### How do you include cost?
Cost per thousand transactions at the target latency. A change that is 20% faster but doubles the bill may be wrong. I show two or three options with cost and risk, and let the owner choose.

### What limits scaling in a typical web system?
In order of frequency: database writes and locks, connection counts, session state on servers, a shared cache with one hot key, synchronous calls to a slow service, and finally network or load balancer limits.

### How do you test with a smaller environment than production?
Scale every tier by the same factor where possible, keep data volume realistic, and compare builds only. For capacity, use several sizes and extrapolate carefully, and state the uncertainty in the report.

## Traps
- Planning with the maximum throughput and not the rate at the latency target.
- Assuming that 10 servers are 10 times one server.
- Forgetting deployments and failures when counting servers.
- Scaling the web tier when the database is the limit.

## Lead angle
Present capacity as a date: "At the present growth we reach the safe limit in the second week of March. Option A costs X each month, option B needs three weeks of work." Managers act on dates.
