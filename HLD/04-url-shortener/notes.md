---
title: URL shortener
priority: 1
jd: Microservices / distributed systems, API testing (REST)
---
## Keywords to say
base62, 7 characters = 3.5 trillion · counter with ranges or random · 301 or 302 · reads dominate, cache · key-value access · expiry · custom alias · click statistics by queue · guessable codes · abuse, malware

## 30-second answer
Two functions: create a short link and forward from it. Reading dominates by far. Each instance fetches a **range of numbers** from a counter and writes a number in **base62**: seven characters are enough for 3.5 trillion links, without collisions. Code and address lie in a store with access by key, a **cache** is in front, so most redirects take a few milliseconds. I answer with **302** if clicks are to be counted, and the click goes into a **queue** so that statistics never slow down the redirect.

## Learn
### Requirements and numbers
Create, redirect, optional alias and expiry, statistics. 100 million new per day: 1,000 per second, reads 10,000, at the peak 30,000. 270 TB in five years with three copies. Redirect p99 below 50 ms, availability 99.99 per cent.

### API and data
```
POST /links      {"url": "https://…", "alias": "sale", "expires": "2027-01-01"}   -> 201 {"short": "https://s.example/3D7"}
GET  /3D7                                                                       -> 302 Location: https://…
table links: code (key), url, owner, created, expires
```

### Draw it
{{diagram: shortener}}

1. **Client, load balancer, service.** "Stateless, many copies."
2. **Number ranges.** "Each instance takes 1,000 numbers at a time. If it dies, we lose some numbers, and that does not matter."
3. **Database.** "Access only by code, so divided by code."
4. **Cache.** "Few links receive most clicks."
5. **Queue and statistics.** "The redirect does not wait."

### The core in code
{{code: shortener.py#base62}}

{{code: shortener.py#service}}

### Alternatives
| Way | Advantage | Disadvantage |
|---|---|---|
| Counter + base62 | no collisions, short | guessable, needs ranges |
| Hash of the address, first 7 characters | same address, same code | collisions must be checked |
| Random | not guessable | check for collisions, more often as it fills |

## Interview questions
### Why base62, and why seven characters?
a–z, A–Z, 0–9 need no encoding in an address. 62⁷ = 3.5 trillion, at 100 million a day enough for almost 100 years.

### 301 or 302?
301 is permanent: browsers remember it, less load, but no more clicks visible and no change possible. 302 is temporary: each click reaches us.

### How do you prevent codes from being guessed?
Do not use the counter directly: scramble the number with a reversible function, or random codes. Private content additionally needs a login.

### The counter fails. What happens?
Instances still have their ranges and continue for minutes. The counter itself runs with replicas.

### Two users shorten the same address. One code or two?
Two, because of owner, statistics and expiry. If saving space matters: a second table from hash to code.

### How do you handle a link that suddenly gets a million clicks?
Cache in the service itself for a few seconds, in addition to the shared one, plus CDN for the redirect if statistics allow it.

### How do expired links disappear?
Check when reading (410 Gone), and delete in the background. Do not reuse codes.

### How do you protect against abuse?
Limit per user, check the address against lists of malware, only allow http and https, no addresses of the internal network, page for reporting.

### How would you test it?
Function: create, forward, alias taken, expired, invalid address, very long address, special characters. Uniqueness: 1 million parallel creations without a duplicate. Load: 30,000 reads per second with a realistic distribution (few hot links), once with an empty cache. Failure: cache off, counter off, a database node off. Security: open redirects, script in the address, guessing.

## Traps
- MD5 shortened to 7 characters without checking for collisions.
- Load test with evenly distributed links: hides the effect of the cache.
- Statistics written synchronously.

## Lead angle
Say which measurement decides whether the cache is large enough: hit rate over time after a restart. The empty cache is the real worst case, not the peak in the evening.
