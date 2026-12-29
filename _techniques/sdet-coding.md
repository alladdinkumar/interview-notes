---
title: Coding tasks for test engineers
priority: 1
jd: Automation framework design, Performance / load testing, Python
---
## Keywords to say
percentile, not average · nearest rank · parse, count, report · bad lines are counted, not hidden · retry with exponential backoff and jitter · only retry what is safe · token bucket · monotonic clock · clock and sleep passed in, so tests are fast · missing, extra, changed

## 30-second answer
SDET rounds often replace a puzzle by a **practical task**: read a log, calculate percentiles, retry a call, limit a rate, compare two results. The code is easy, so the interviewer looks at the details: bad input, empty input, clear output, and whether it can be **tested**. I always pass the clock and the sleep function as parameters. Then a test of a 30-second backoff runs in a millisecond.

## Learn
### What is judged
| Aspect | Good sign |
|---|---|
| Questions | Format of the line? How large? What about bad lines? |
| Structure | Reading, calculating and printing are separate |
| Robustness | Empty file, broken line, division by zero |
| Memory | Line by line, not the whole file |
| Test | Two or three cases without being asked |

{{language-notes}}

### 1. Percentile
**Nearest rank:** sort, then take the value at rank ⌈p · n / 100⌉. Other tools interpolate, so say which definition you use. With whole numbers no rounding error is possible.

{{solution: percentile}}

### 2. Summary of an access log
For each endpoint: number of requests, server errors, p95. Lines that do not match are **counted** and reported.

{{solution: log-summary}}

### 3. Retry with backoff and jitter
Waiting time doubles up to a limit, and is chosen at random between 0 and that value (**full jitter**). Without randomness all clients come back at the same moment. Only known temporary errors are retried, and the last error is passed on.

{{solution: retry}}

### 4. Rate limiter: token bucket
Tokens flow in at a fixed rate up to a maximum. Each request takes one. Short bursts are allowed, and the average is limited.

{{solution: rate-limit}}

### 5. Compare expected and actual records
Three lists: missing, extra, changed. This is far more useful than "not equal".

{{solution: compare-records}}

### Practise next
Logger rate limiter (LC 359) · Design hit counter (LC 362) · Group anagrams (LC 49) · Merge intervals (LC 56) · First unique character (LC 387) · Valid parentheses (LC 20)

## Interview questions
### The log file has 50 GB. What changes?
Read line by line and keep only counters. Exact percentiles would need all values, so use a histogram with fixed buckets (or HDR histogram, t-digest). Split the file and process parts in parallel, then **merge the histograms**. Percentiles themselves can never be averaged.

### Why percentiles and not the average?
Latency has a long tail. With 99 requests of 10 ms and one of 10 s, the average is 110 ms, which describes nobody. p50 shows the normal user, p99 the unlucky one.

### Which calls may be retried?
Those that can be repeated safely: reads, or writes with an idempotency key. And only for temporary errors: timeout, 429, 503. Never for 400 or 401. Limit the attempts **and** the total time.

### Token bucket or sliding window?
Token bucket: two numbers per client, allows bursts. Sliding window: exact count in each window, but stores times. Fixed window: simplest, but allows double the rate at the border between two windows.

### Why a monotonic clock?
The wall clock can jump, by time synchronisation or by hand. Differences measured with it can be wrong or even negative. For durations always use the monotonic clock.

### How do you test the retry function without waiting?
Pass a fake sleep that records the waiting times and a call that fails twice. Check: number of calls, waiting times within the limits, the last error is raised, other errors are not retried.

### Other typical tasks?
Find duplicate test IDs, parse a CSV line with quotes, check a JSON response against required fields, compare version numbers, find requests that started but never finished, group failures by their message, run a list of checks in parallel with a time limit.

## Traps
- Reading the entire file at once.
- Hiding broken lines with an empty `except`.
- Retrying everything, including defects of your own code.
- A real `sleep` in unit tests.

## Lead angle
Ask one question before writing: "Who reads the result, and what do they decide with it?" It changes the output from a list of numbers into "checkout is slower than the limit", and it is exactly what a lead is hired for.
