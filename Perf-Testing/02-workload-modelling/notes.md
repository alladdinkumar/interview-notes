---
title: Workload modelling and Little's Law
priority: 1
jd: Performance / load testing
---
## Keywords to say
workload model · open model · closed model · arrival rate · concurrency · think time · pacing · Little's Law · transaction mix · peak hour · ramp-up · production logs

## 30-second answer
A workload model describes **who does what, how often, with which data**. I take it from production logs: busiest hour, mix of actions, session length. Then I choose the model. **Open** means arrivals keep coming whatever the response time, as on a public website. **Closed** means a fixed number of users who each wait for an answer, as in a call centre. Little's Law connects them: *concurrency = throughput × time in system*.

## Learn
### Little's Law
*L = λ × W*: users in the system = arrivals per second × seconds each one stays.

| Known | Find | Working |
|---|---|---|
| 200 requests/s, 0.25 s each | Requests in flight | 200 × 0.25 = **50** |
| 500 users, 2 s response, 8 s think time | Rate | 500 ÷ (2 + 8) = **50 per second** |
| Need 100 journeys/s, each lasts 30 s | Users | 100 × 30 = **3,000** |
| Pool of 4 connections, 20 ms per query | Maximum rate | 4 ÷ 0.020 = **200 per second** |

### Think time and pacing
**Think time** is the pause between steps, copying a person who reads. **Pacing** is the fixed gap between the **start** of one iteration and the start of the next, so the rate does not change when the server slows.

*Pacing = users × 3600 ÷ iterations per hour.* For 100 users and 6,000 orders an hour: 100 × 3600 ÷ 6000 = **60 s**. If the journey takes 22 s, the tool waits 38 s more.

### Open or closed: measured on the practice server
The order call uses a pool of 4 connections for 20 ms, so the limit is about 200 a second.

| Open: arrivals per second | Median | p95 | | Closed: users, no think time | Orders/s | Median |
|---:|---:|---:|---|---:|---:|---:|
| 50 | 21 ms | 24 ms | | 4 | 188 | 21 ms |
| 100 | 21 ms | 24 ms | | 8 | 195 | 41 ms |
| 180 | 21 ms | 22 ms | | 20 | 196 | 104 ms |
| **210** | **254 ms** | **471 ms** | | 50 | 201 | 260 ms |
| **250** | **767 ms** | **1,426 ms** | | | | |

*Five-second runs with k6 on a laptop. Longer runs above 200 a second would keep getting slower without end.*

What to say about it:
- Below the limit, more load costs **nothing**. Just past it, the queue grows and latency explodes.
- In the closed model the rate stays near 195 and only the time grows. Little's Law predicts it: 50 ÷ 195 = 0.256 s, measured 0.260.
- The closed model **protects** the server, because users wait. Real visitors do not, so a closed test can hide the failure.

### Building the model from logs
{{code: workload.py#mix}}

1. Take the busiest hour of the last months, then the busiest minute inside it.
2. Count requests for each action, and turn it into percentages.
3. Add growth and margin, commonly 1.5 to 2 times.
4. Keep the skew of data: which products, which customers.
5. Validate: run the model at today's load and compare server metrics with production.

## Interview questions
### How do you create a realistic workload model?
Use the five steps above. The step most people forget is the last: if the model at current load does not produce similar CPU, query counts and cache hit ratio to production, the model is wrong.

### What is Little's Law, and how do you use it?
*L = λ × W*, true for any stable system whatever the distribution. I use it to work out how many virtual users I need, to check a result (rate × time must match the concurrency), and to size pools. If the numbers do not match, the generator or the measurement is at fault.

### Open model versus closed model?
Open: new arrivals do not depend on responses, for public websites and APIs. Closed: a fixed population that waits, for call centres, batch workers, or connection-limited clients. If I must pick one for an internet-facing API, it is open, because it shows queues honestly.

### Think time versus pacing?
Think time sits between steps and copies human behaviour. Pacing fixes the time from start to start, so each user gives a steady rate even when responses slow down. For a rate target I use pacing or an arrival-rate executor.

### How many virtual users do I need for 1,000 requests a second?
It depends on how long each iteration takes. If a request takes 200 ms with no pause: 1,000 × 0.2 = 200 busy users, and I would allow twice that for slowdowns. With 5 s of think time: 1,000 × 5.2 = 5,200 users.

### Calculate pacing: 50 users, 3,000 transactions an hour.
One transaction every 50 × 3600 ÷ 3000 = 60 seconds for each user. If a transaction takes 15 s, the wait is 45 s.

### All your virtual users use the same account. Is that a problem?
Yes. The same rows are read, so caches make it look too fast. Or the same rows are updated, so locks make it look too slow. Sessions may also cancel each other. I use as many accounts as there are concurrent users, with a realistic spread.

### How do you choose the ramp-up time?
Long enough that starting users is not itself the test: commonly 10 to 15% of the duration, or a rate similar to real growth. Login storms are a separate spike test. I measure only the steady part.

### Which peak should we test for?
The highest expected in the life of the release: last year's peak × growth × margin. I also ask for planned events such as a sale or a notification sent to all users, because marketing creates larger peaks than nature.

### How do you model an API used by several client types?
As separate scenarios running together, each with its own rate and mix: mobile, web, partners, background sync. Then results can be read for each client, and one can be raised without the others.

## Traps
- "Concurrent users" without defining it. Say sessions, active users or requests in flight.
- No think time, then claiming "500 users" when it behaves like 10,000.
- Uniform random data. Real access is skewed, and hot rows are where locks happen.
- Using a closed model for a public site and concluding "it just gets a little slower".

## Lead angle
Show the arithmetic on the whiteboard. Very few candidates check a load test result with Little's Law, and it takes ten seconds: *"200 users, 1.2 s response, 3 s think time should give 48 a second. You report 30, so something is limiting the generator or there are hidden waits."*
