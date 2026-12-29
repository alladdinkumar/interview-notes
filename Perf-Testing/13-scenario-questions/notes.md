---
title: Performance scenario questions
priority: 1
jd: Performance / load testing
---
## Keywords to say
clarify the target · check the generator · compare with baseline · first resource to saturate · split the data · reproduce small · one change · verify under the same load · prevent

## 30-second answer
For any "it is slow, what do you do" question, use one order: **clarify** (what, how slow, since when, for whom), **check the measurement**, **split** the problem by layer, **prove** the cause, **fix one thing**, **verify at the same load**, and **prevent**. Say which evidence would make you go left or right. The interviewer is judging the path, not the guess.

## Learn
### Opening questions that save hours
1. What is the number, and what was it before?
2. Since when, and what changed then?
3. Everyone, or a group: region, customer, device, action?
4. All the time, or at certain hours?
5. Where was it measured: browser, load balancer or server?

### Typical causes by pattern
| Pattern | Look first at |
|---|---|
| Slower every day, fixed by a restart | Memory leak, unbounded cache, log growth |
| Slow every hour on the hour | Scheduled job, backup, cache expiry |
| Slow only for big customers | Missing index, N+1, loading everything |
| Slow after a deployment, then fine | Cold cache, compilation, connection creation |
| Slow only at peak | Pool, locks, autoscaling delay |
| Slow only from far away | Round trips, no CDN, no connection reuse |

## Interview questions
### Production is slow right now. What are your first ten minutes?
Confirm on the dashboard: which service, which percentile, since when. Look for a change at that time: deployment, configuration, traffic, dependency. If a deployment matches, roll back first and analyse later. If not, follow traces to the slowest span. Post a short update every ten minutes.

### Average response is 200 ms, but customers complain.
Look at p95, p99 and maximum, and split by customer, region and action. Compare with browser timings, because server numbers do not include network and rendering. Often a few big customers are 20 times slower than the rest, and the average cannot show that.

### The recorded script works once and fails on replay.
Dynamic values: session ID, CSRF token, timestamps, order IDs. Compare two recordings to find what changes, extract each from the earlier response, and replace it. Also check cookies, unique data and expired sign-in. Add an assertion on content, because a login page also returns 200.

### The test shows 0% errors and very fast answers. What is wrong?
Too good to be true. Probably an error page or a login page with status 200, everything from cache, or a stub answering. I check response size and body, assert on content, and look at the database for the records that should exist.

### At 500 users errors begin. How do you proceed?
Read the error type first. Then see what saturated just before: connections, threads, file handles, pool, memory. Check configured limits near 500. Run steps at 400, 450 and 500 to find the exact point, and confirm that the generator has no such limit itself.

### The nightly batch overlaps with the morning peak. What do you test?
Both together, with production data size. Measure the effect on users and the batch duration. Options: move it, split it into small parts, limit its rate, run it on a replica. Then add the combined scenario to regression, because the batch grows with data.

### The new release is 15% slower, but within the target. Do you approve it?
I would release if there is headroom, but record it and find the cause. Three releases like this mean 52% slower. If the cause is known and accepted, such as an added security check, update the baseline on purpose.

### Two runs of the same test differ by 30%.
I cannot conclude anything until that is explained. Check other work on the environment, cache state, data left by the first run, autoscaling, generator health, and test length. Then run the same build five times to learn the normal variation.

### A spike test succeeds, but the system stays slow afterwards.
It did not recover. Usual causes: queues still draining, retry storms, connections stuck, heap full, autoscaling already going down. Measure the recovery time as a result of its own. Overload protection such as load shedding normally fixes it.

### How would you load test a login journey?
Unique accounts, a realistic arrival rate for 9 a.m., correlation of the token, a share of wrong passwords, and check lockout and rate limit rules with the security team. Watch CPU, since password hashing is slow on purpose, and the session store. Decide whether tokens are reused as in real life, because logging in on every iteration overstates it.

### How do you test an API protected with OAuth?
Get tokens before the main load, reuse each until near expiry, as a real client does, and refresh in the background. Test the token endpoint on its own. If the identity provider is a third party, ask permission or use a stub, or you may be load testing them.

### How would you test WebSockets or server-sent events?
The main number is **open connections**, not requests. Ramp up connections slowly, hold them, and send messages at a realistic rate. Measure connection time, message delay with timestamps, lost messages, memory per connection, and what happens when a server restarts and 100,000 clients reconnect together.

### How do you test a system that uses Kafka?
Produce at the target rate with realistic keys and sizes. The key metric is **consumer lag**: it must stay flat. Then end-to-end time from produce to processed, behaviour when a consumer dies (rebalance), and how long it takes to catch up after a one-hour stop.

### Third-party services are in the journey. How do you load test?
Stub them with realistic delay and error rates taken from production. Then one small agreed test with the real one. Also test our side when it is slow, because that is the more likely incident.

### Virtual users are blocked or locked out during the test.
A web firewall, a rate limit by address or an account lock sees the generator as an attacker. Agree on an allow-list for the test addresses, use several addresses and enough accounts. Then run one separate test **with** protection on, to prove that it works.

### How do you test the performance of a mobile app?
Three parts. The backend under load as for any API. The device: start time, memory, battery, frames per second on a low-end phone. The network: 4G with loss and delay, and changing between networks. Users judge the sum.

### How do containers and Kubernetes change performance testing?
Limits matter: CPU limits cause throttling, which looks like random latency. Watch throttled time, memory kills, pod start time, and neighbours on the node. Fix requests, limits and replica counts during comparisons, and test autoscaling separately.

### How does caching affect your results?
A test that repeats the same few keys measures the cache, not the system. Use a realistic key distribution, report the hit ratio, and test the cold case and the moment many keys expire together, because the database then receives everything at once.

### You are given one day to assess the performance of an unknown system.
Morning: the two main journeys, targets, architecture on one page, monitoring access. Midday: a script with 1 user, then steps to the expected peak. Afternoon: find the first limit, confirm it with one repeat. End of day: one page with safe load, first bottleneck, biggest risk, and what I did not test.

## Traps
- Jumping to a cause ("it is the database") before splitting the problem.
- Not questioning the measurement itself.
- Forgetting to verify the fix under the same load.
- Ending without prevention.

## Lead angle
After each answer, add who you would inform and when. Performance problems are cross-team by nature, and leading means keeping five people working on one timeline.
