---
title: Rate limiter as a class
priority: 2
jd: OOP and design patterns, API testing (REST)
---
## Keywords to say
interface `allow(key)` · token bucket: two numbers · refill when asked, no timer · `steady_clock`, from outside · lock per bucket · clear away idle keys · strategy for the algorithm · `try` or wait · exact at the border

## 30-second answer
The interface is small: `bool allow(key)`. Behind it a **token bucket** per key: number of tokens and time of the last refill. I need no timer, because on each call I calculate how much has been added since then. The clock is a parameter: `steady_clock` in reality, a variable in the test. The map has a lock that I hold only briefly, and each bucket has its own, so customers do not block each other. Buckets that are **full again** can be deleted without anyone noticing, so memory does not grow for ever.

## Learn
### Draw it
{{diagram: limiter}}

### The code
{{code: limiter.cpp#bucket}}

{{code: limiter.cpp#limiter}}

## Interview questions
### Why refill when asked and not by a timer?
A timer over a million buckets costs constantly. The calculation needs one multiplication and only for active ones.

### Why `steady_clock` and not `system_clock`?
The system clock can jump (NTP, daylight saving, by hand). Then tokens would suddenly appear or be missing. `steady_clock` only runs forward.

### How do you make it safe for threads?
Refill, compare, subtract under one lock per bucket. Alternative: an atomic number with compare-and-swap: faster, harder to read. Start with the lock and measure.

### How do you prevent the map from growing without a limit?
Regularly remove buckets that are full again. By definition a new one behaves identically. Test: a million different keys, then clear up.

### How do you make the algorithm exchangeable?
Interface `Limiter` with `TokenBucket`, `SlidingWindow` and others. Configuration decides via a factory.

### What does the caller learn on refusal?
Better than `bool`: the time until the next permitted call. From it comes `Retry-After`.

### And a limiter that waits instead of refusing?
For clients: `acquire()` calculates the waiting time and sleeps outside the lock. For servers refuse, otherwise threads pile up.

### One process is not enough. What changes?
State to Redis with an atomic script, the interface remains. For this see the design in the HLD folder.

### Which tests?
Burst equals capacity, one more refused. Exactly after 1/rate one allowed, a moment earlier not. A long pause does not give more than the capacity. Two keys independent. 8 threads with a stopped clock: exactly capacity successes. Long run: number ≤ capacity + rate × time.

## Traps
- `sleep` in tests: slow and unreliable.
- Integer division on refilling: at high call rates nothing is ever added.
- Holding the lock of the map during the whole calculation.

## Lead angle
The last test is a **property** and not an example: for any sequence of calls, never more than capacity + rate × time. Say this sentence. It is the actual specification of a limiter.
