---
title: Memory ordering
priority: 3
jd: Computer architecture / hardware, C / C++
---
## Keywords to say
store buffer · reordering by compiler and CPU · sequential consistency · acquire, release, relaxed · happens-before · fence, barrier · x86: strong (TSO), ARM: weak · data race = undefined behaviour · publish pattern · litmus test · code that works on x86 and fails on ARM

## 30-second answer
Within one thread everything looks as if it ran in order. For **other** threads that is not guaranteed: compiler and processor may change the order of memory accesses, for example because writes wait in a **store buffer**. **x86** allows only one kind of change: a later read may overtake an earlier write to another address. **ARM** allows many more. To be safe I use locks or atomics. A **release** write publishes everything written before it, and whoever reads it with **acquire** sees all of that. Errors here often appear only on ARM, under load and rarely, so tests on both architectures are necessary.

## Learn
### Publish data to another thread
{{code: ordering.cpp#publish}}

### Which orders are allowed?
This small program tries all interleavings, with and without store buffers. Both threads write their own variable and then read that of the other.

{{code: orders.py#model}}

{{code: orders.py#result}}

### What may overtake what?
| | x86 | ARM |
|---|---|---|
| read after read | no | yes |
| write after write | no | yes |
| write after read | no | yes |
| read after write (other address) | **yes** | yes |

## Interview questions
### Why do processors change the order at all?
So as not to wait. A write into memory takes long, so it goes into a store buffer, and the core continues.

### What do acquire and release mean?
Release at writing: nothing from **before** moves behind it. Acquire at reading: nothing from **after** moves ahead of it. Together: everything before the release is visible after the acquire. Lock and unlock do exactly this.

### What is `memory_order_relaxed` good for?
Only atomicity, no order: counters and statistics that nobody uses to conclude something about other data.

### What is sequential consistency?
All threads see one common order of all operations, as if they ran one after another. It is the default of `std::atomic` and the easiest to understand, but costs a fence.

### Is `volatile` enough?
In C and C++ no: it prevents only optimisation of this access, for hardware registers. In Java and C#, `volatile` does have acquire and release meaning.

### The code runs on x86 for years and fails on ARM. Why?
A missing barrier that x86 hides through its strong model. Typical: a flag as a normal variable after data. Hence ThreadSanitizer, which recognises the race independently of the processor.

### What is a data race in the sense of C++?
Two threads access the same place, at least one writes, without atomics or order between them. That is undefined behaviour, not only "an old value".

### How do you test such code?
ThreadSanitizer, long stress on **real** ARM machines with many cores, litmus tests, model checkers for small cores of the algorithm. Code review by someone who knows the subject.

### Double-checked locking: what was wrong?
Without atomics the pointer could be visible before the finished object. Today: `static` local variable in C++, which is safe, or `std::call_once`.

## Traps
- Using `relaxed` "for performance" without a proof.
- `sleep` hides the problem.
- An emulator of ARM on x86 usually keeps the strong order and finds nothing.

## Lead angle
If the product moves to ARM servers, plan a separate risk item for it: stress tests of all self-made lock-free parts, on real hardware, for hours. A functional regression run alone does not find these errors.
