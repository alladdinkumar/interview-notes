---
title: Load balancers
priority: 1
jd: Networking / TCP-IP, Microservices / distributed systems, Performance / load testing
---
## Keywords to say
layer 4 or layer 7 · round robin, least connections, two random choices, consistent hashing · health check: active, passive · sticky session · connection draining · TLS termination · `X-Forwarded-For` · retry budget, circuit breaker · slow start · active-passive, VIP · thundering herd

## 30-second answer
A load balancer distributes requests over several servers and takes failed ones out by **health checks**. **Layer 4** works with addresses and ports, is fast and does not look inside. **Layer 7** understands HTTP and can route by path, end TLS and repeat requests. Round robin is fine for similar requests. If their duration varies, **least connections** is better, and with many balancers **two random choices**. I test above all the **changes**: server fails, server comes back, deployment under load, one server becomes slow without failing.

## Learn
### Compare the methods
20 per cent of the requests take ten times as long, and one of the servers is slower.

{{code: balance.py#methods}}

{{code: balance.py#result}}

| Method | p99 in this simulation (shortest possible for a long request on the slow server: 20) |
|---|---|
| Round robin | about 1,150: the slow server gets as much as the others, and its queue grows without end |
| Two random choices | about 22 |
| Least connections | about 20 |

### Consistent hashing
The same key always goes to the same server, for caches and sessions. If one server is lost, only **its** keys move, while with `hash % n` nearly all would.

{{code: balance.py#hashing}}

## Interview questions
### Layer 4 or layer 7?
Layer 4: any protocol, low latency, the connection stays with one server. Layer 7: routing by path and header, retries, HTTP/2 and gRPC per request, more CPU.

### How does a health check work, and what goes wrong?
The balancer calls an address such as `/health` each few seconds and removes the server after several failures. Mistakes: the check is too shallow (process runs, database gone), or too **deep**: a shared dependency fails and **all** servers are taken out at once.

### What are sticky sessions?
All requests of a user go to the same server, by cookie or address. Simple for sessions in memory, but uneven load, and a failure loses sessions. Better: sessions in a shared store.

### What is connection draining?
A server that is being removed gets no new requests and may finish the running ones. Test: deployment under load with zero errors.

### One server answers with errors very quickly. What happens with least connections?
It has few open connections because it fails so fast, and so attracts **more and more** requests. Therefore it needs passive checks that count errors.

### One server is slow but not dead. How do you notice it?
Average looks good, p99 is bad. Compare latency **per server**. Remedies: least connections, outlier detection, a second request after the p95 time (hedging).

### Who balances the load balancer?
Two units with one virtual address (VRRP), or several addresses through DNS or anycast. Test the failover and measure the interruption in seconds.

### How do retries make a failure worse?
Each level repeats three times, so three levels turn one request into 27. Limit: retry only at one level, with a budget such as 10 per cent, waiting with random share, and circuit breaker.

### The application sees only the address of the balancer. What to do?
`X-Forwarded-For` or proxy protocol. Accept it only from known balancers, since clients can forge it.

### How do you test a load balancer?
Distribution, removal and return of servers, draining, sessions, limits for connections, TLS, long connections, large bodies, timeouts, failover, change of configuration under load.

### How can the load generator distort the result?
All requests from one address with sticky by address: only one server works. Or DNS is resolved just once.

## Traps
- A new server with empty cache gets full load at once. Use slow start.
- Idle timeout of the balancer longer than that of the server: rare 502.
- Even number of requests is not even **load**.

## Lead angle
A small table I ask for in each project: what happens if one server, one zone, the balancer itself or the database fails, how long the interruption is, and who has tested it when. Empty cells are the plan for the next chaos day.
