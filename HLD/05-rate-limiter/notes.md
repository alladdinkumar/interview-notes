---
title: Rate limiter
priority: 1
jd: Microservices / distributed systems, API testing (REST)
---
## Keywords to say
token bucket: burst and rate · fixed window, sliding window · 429, `Retry-After` · key: user, address, API key · Redis with an atomic script · fail open or closed · at the gateway · local plus global · fairness between customers · load shedding

## 30-second answer
A limiter protects against overload, misuse and costs. It sits at the **gateway**, before expensive work. My default is the **token bucket**: a bucket holds up to B tokens and refills with R per second. That permits short bursts and keeps the average. With several gateways the count lies in **Redis**, changed by a script that runs **atomically**, otherwise two requests take the last token. Refused requests receive **429 with `Retry-After`**. If Redis fails I usually let requests through (**fail open**), with a rough local limit as protection.

## Learn
### Draw it
{{diagram: limiter}}

1. **Client → gateway.** "Here I still know who it is, and nothing expensive has happened."
2. **Rules.** "Limit per plan, loaded every minute and kept in memory."
3. **Redis.** "One counter per key, atomic."
4. **429 back or on to the service.**
5. **Metrics.** "Refused per customer, otherwise nobody notices a wrong rule."

### The three algorithms
{{code: limiters.py#bucket}}

{{code: limiters.py#windows}}

{{code: limiters.py#check}}

| Algorithm | Memory | Behaviour |
|---|---|---|
| Fixed window | 1 number | up to double at the edge of the window |
| Sliding log | every request | exact, expensive |
| Sliding window counter | 2 numbers | nearly exact |
| Token bucket | 2 numbers | burst allowed, average kept |
| Leaky bucket | queue | even output, adds delay |

### Atomic in Redis
```lua
-- KEYS[1] = bucket, ARGV = rate, capacity   (not run here)
local t = redis.call('TIME'); local now = t[1] + t[2] / 1e6
local b = redis.call('HMGET', KEYS[1], 'tokens', 'at')
local tokens = math.min(ARGV[2], (tonumber(b[1]) or ARGV[2]) + (now - (tonumber(b[2]) or now)) * ARGV[1])
local ok = tokens >= 1
if ok then tokens = tokens - 1 end
redis.call('HSET', KEYS[1], 'tokens', tokens, 'at', now)
redis.call('EXPIRE', KEYS[1], math.ceil(ARGV[2] / ARGV[1]) + 1)
return ok and 1 or 0
```

## Interview questions
### Which algorithm do you choose, and why?
Token bucket: few data, allows normal short bursts, easy to explain to customers. For exact billing the sliding log.

### What is wrong with the fixed window?
100 per minute: 100 in the last second of one minute and 100 in the first of the next. So 200 within two seconds.

### Where does the race condition arise?
Read, compare, write as three steps: two gateways both read "1 left". Hence one atomic script, or `INCR` with expiry for the fixed window.

### Redis costs one network trip per request. How do you reduce that?
Fetch tokens in batches (for example 10 at a time per gateway), or count locally and compare regularly. Slightly less exact, much faster.

### Fail open or fail closed?
Open for normal traffic, because the limiter must not take down the whole service. Closed for login attempts, payments and expensive AI calls. Define it as a requirement and test it.

### By which key do you limit?
Customer or API key first. The address is weak: a whole company shares one, attackers have many. Often several limits at once: per user, per customer, in total.

### What should a good client do?
Honour `Retry-After`, otherwise wait exponentially with jitter, and limit itself.

### Limiting or load shedding?
Limiting: per customer, by rule. Shedding: the system is overloaded and throws away the less important requests, whoever they come from.

### How do you test a rate limiter?
Exactly at the limit, one above it, after refilling, burst. Many parallel requests through **several** gateways: count the successes, never more than allowed. Clock changes, failure and slowness of Redis, change of rules while running, two customers: one overloads, the other must not notice. Headers and body of the 429.

### How does the limiter influence your load test?
The test stops at 429 and measures the limiter. Use several accounts, or a separate rule for the test, and treat 429 as its own category in the report.

## Traps
- Sleeping in the server instead of refusing: holds connections.
- Counting refused requests also as used, so a client never recovers.
- Only testing through one gateway.

## Lead angle
Ask how the limits were found. They should come from a **capacity test**, with reserve, and be checked after each larger release. Limits that were guessed protect nobody.
