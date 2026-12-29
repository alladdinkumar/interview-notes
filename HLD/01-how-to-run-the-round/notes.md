---
title: How to run the system design round
priority: 1
jd: Microservices / distributed systems, Leadership / mentoring
---
## Keywords to say
requirements first · functional, non-functional · scope: what we leave out · estimate · API · data model · draw from left to right · follow one request · bottleneck · trade-off · failure · monitoring · "I choose X because Y, the price is Z"

## 30-second answer
I work in fixed steps. **Clarify** what the system must do and how large it is, **estimate** roughly, write down the **API and data**, **draw** the simple version and follow one request through it. Then I go **deep** into one or two difficult places, name **failures** and how we notice them, and finish with a short summary. I state each choice with its price. As a QA lead I add what others forget: how the design is **tested**, which load proves it, and how it is released safely.

## Learn
### The plan for 45 minutes
| Minutes | Step | You say |
|---|---|---|
| 0 to 5 | Requirements | "Who uses it, and which three functions matter? How many users? What may be delayed, what must never be lost?" |
| 5 to 10 | Estimate | "10 million a day are about 100 per second, 300 at the peak. Reads dominate, 100 to 1." |
| 10 to 15 | API and data | "Two calls: create and read. One table with this key." |
| 15 to 25 | Drawing | "I start with the simplest version that works." |
| 25 to 38 | Deep dive | "The hard part is … There are two ways …" |
| 38 to 43 | Failure, operation, test | "If the cache fails … We would notice it from …" |
| 43 to 45 | Summary | "To sum up … With more time I would …" |

### The template
Draw this frame in every round and rename the boxes. The file can be opened in draw.io and changed.

{{diagram: template}}

### Drawing order
1. Client and load balancer at the left. "Requests come in here."
2. Service in the middle. "Stateless, so I can add more."
3. Database at the right. "The source of truth."
4. Cache above it. "Because reads dominate."
5. Queue and workers below. "Whatever the user need not wait for."
6. Monitoring at the edge. "So that we notice it before the customer."

### Sentences that help
- "Let me check that I have understood the goal."
- "I assume X. Stop me if that is wrong."
- "There are two options. For this load I take the first, because …"
- "This is the weakest point of my design, and this is what I would do about it."

## Interview questions
### What is the first thing you do when you hear "design X"?
Ask who uses it, for what, and how large. Then limit the scope aloud: three functions in, the rest out. Without this step everyone designs a different system.

### Which non-functional requirements do you ask about?
Load (average and peak), latency at p99, availability, consistency, durability, growth, regions, data protection, cost.

### How detailed should the estimate be?
One minute, rounded to powers of ten. It must lead to a **decision**: one database or many, cache or not, how much storage.

### What do you do if you do not know a technology?
Name what the part must be able to do, not the product: "a store with fast access by key, and data expire by themselves". Then mention a product you know.

### The interviewer disagrees. What now?
Take it as a hint. Repeat the concern, compare both ways by the requirement, and change the design if it is better. Defending at all costs is a bad sign.

### How do you decide where to go deep?
Where the requirement is hardest: many writes, a hot key, exactly-once effect, fairness between customers. Offer a choice: "I could go into storage or into delivery. Which is more interesting for you?"

### What is expected of a QA lead or SDET in this round?
The same basics, plus testability: how to test each part alone, how to generate load, how to inject failures, test data, observability, safe release. Often the task itself is a test platform: see the load testing and automation platforms in this folder.

### Monolith or microservices?
Start with a well-structured monolith if the team is small. Separate where load, release rhythm or responsibility differ. Each separation costs network, operation and more difficult tests.

### How do you finish?
Three sentences: what the design does, its main trade-off, what comes next.

### How would you test this design?
A question that fits every system. Contract tests between services, integration tests with real databases, load test with the numbers from the estimate, failure of each box in the drawing, data comparison, canary release with a comparison of metrics.

## Traps
- Drawing before asking.
- Listing products (Kafka, Redis, Kubernetes) without a reason.
- Talking for ten minutes without contact with the interviewer.
- Never mentioning failures.

## Lead angle
Go through each arrow in your drawing and say what happens when it is **slow**, not only when it is down. That is the view of a performance tester, and few candidates bring it.
