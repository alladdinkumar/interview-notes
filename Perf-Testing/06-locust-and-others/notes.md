---
title: Locust, Gatling, LoadRunner and choosing a tool
priority: 2
jd: k6 / Locust / Gatling
---
## Keywords to say
Python user classes · wait time · constant pacing · task weight · master and workers · injection profile · protocol support · licence · tool selection criteria · proof of concept

## 30-second answer
**Locust** describes users as Python classes, which suits a Python team: I can use the same clients as in functional tests, and any protocol with a Python library. **Gatling** is a compiled tool with a clear distinction between open and closed injection and good reports. **LoadRunner** covers old and unusual enterprise protocols, at a licence cost. I choose with a list of needs and a one-week trial on our hardest scenario.

## Learn
### Locust
{{code: locustfile.py}}

A 15-second run with 50 users against the practice server gave 784 requests, 0 failures, 52 requests a second, and p95 of 30 ms overall. The three actions behave very differently (products 2 ms, orders 23 ms), so read the rows and not only the total.

| Wait function | Meaning |
|---|---|
| `between(1, 3)` | Random think time |
| `constant(2)` | Fixed think time |
| `constant_pacing(10)` | Start one task every 10 s, whatever the response time |
| `constant_throughput(0.5)` | At most 0.5 tasks a second per user |

**Scale:** `locust --processes 4` uses several cores (Linux and macOS). For several machines, start one with `--master` and the others with `--worker --master-host <address>`. Python uses one core per process, so watch the generator's CPU.

### Gatling injection
| Open | Closed |
|---|---|
| `atOnceUsers(100)` | `constantConcurrentUsers(100).during(60)` |
| `rampUsers(500).during(60)` | `rampConcurrentUsers(10).to(200).during(300)` |
| `constantUsersPerSec(50).during(600)` | |

Tests can be written in Java, Kotlin, Scala, JavaScript or TypeScript.

### Comparison
| | JMeter | k6 | Locust | Gatling | LoadRunner |
|---|---|---|---|---|---|
| Script | XML through a GUI | JavaScript | Python | Java, Kotlin, Scala, JS | C, others |
| Users per machine | Hundreds to low thousands | Thousands | Thousands, one core per process | Thousands | Varies |
| Protocols | Very many | HTTP, WebSocket, gRPC, browser | HTTP, plus any Python library | HTTP, WebSocket, JMS and more | Most, including old ones |
| Open model | Plugin, experimental thread group | Built in | Limited, through pacing | Built in | Goal-oriented scenarios |
| CI | Good | Excellent | Good | Excellent | Heavier |
| Cost | Free | Free, paid cloud | Free | Free, paid enterprise | Licence |

*Users per machine depend on the script and response size. Measure on your own generator.*

## Interview questions
### How do you choose a load testing tool?
Needs first: protocols, open model, rate required, team language, CI, reports, licence, data rules. I score two or three candidates, build our hardest scenario in each, usually login plus correlation plus file upload, and check that the generator itself is not the limit. I also ask who will maintain it in two years.

### When would you use Locust?
Python team, complex user logic, or an unusual protocol with a Python library. I would avoid it for very high request rates from one machine, unless I use its faster HTTP client and several processes.

### How do you control the request rate in Locust?
It is a closed model, so the rate comes from users and wait time. `constant_throughput` or `constant_pacing` keeps a steady rate as long as there are enough users. If responses take longer than the pacing interval, the rate falls. I check the achieved rate in the results.

### How does Locust handle thousands of users in Python?
With gevent: each user is a small cooperative task, not an operating system thread, and gives way while waiting for the network. A long calculation inside a task blocks all others in that process, so heavy parsing must be avoided.

### Gatling versus JMeter?
Gatling scripts are code, use asynchronous I/O and need fewer resources, and open and closed models are explicit. JMeter has more protocols, plugins and people who know it. For HTTP APIs with a JVM team, I would choose Gatling.

### What is LoadRunner, and what are its parts?
A commercial suite. VuGen records and edits scripts, Controller runs scenarios, load generators create the load, Analysis reports. Its strength is protocol coverage such as SAP and Citrix. Similar ideas have other names in other tools: transaction, rendezvous point, pacing, correlation, parameterisation.

### What is a rendezvous point?
A place where virtual users wait until a chosen number has arrived, then continue together, to create real simultaneous pressure. In JMeter it is the Synchronizing Timer.

### Could you write your own load generator?
Yes, a simple one in Python with threads or asyncio, a rate schedule and a histogram, and it is a common interview exercise. But I would not maintain it as a product. The hard parts are accurate timing, coordinated omission, distribution and reporting.

### We have 300 JMeter scripts and want k6. How would you move?
Not all at once. Keep JMeter for what works, write new services in k6, convert the ten most-run plans first, and run both for one release to compare the numbers. Retire scripts nobody has run in a year.

## Traps
- "Tool X is the best." Always answer with criteria.
- Comparing tools by users per machine without the same script.
- Trusting a tool's result without looking at its own CPU.
- Forgetting licence and data location in enterprises.

## Lead angle
Standardise on one main tool and one exception path. The gain is in shared scripts, dashboards and skills. The tool matters less than having targets, a workload model and somebody who reads the results.
