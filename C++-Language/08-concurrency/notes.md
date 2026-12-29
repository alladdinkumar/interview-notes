---
title: Concurrency in C++
priority: 2
jd: C / C++, OS / kernel internals
---
## Keywords to say
`std::jthread`, join · `lock_guard`, `unique_lock`, `scoped_lock` for several · condition variable with a condition · `atomic` · `async`, `future`, `promise` · `shared_mutex` · `call_once` · data race = undefined behaviour · ThreadSanitizer · deadlock: same order · `stop_token`

## 30-second answer
I protect shared data with a **mutex** and always through a guard object, so that it is released on an exception as well. For two locks at once `scoped_lock`, which avoids a deadlock. To **wait** for something I use a condition variable with a condition, never a loop with `sleep`. For a counter an **`atomic`** suffices. Results from another thread come through a **`future`**. `std::jthread` joins by itself and can be asked to stop. A data race is **undefined behaviour** in C++, not just a wrong value, and that is why ThreadSanitizer belongs in the pipeline.

## Learn
### Print in turns: the classic task
{{code: concurrency.cpp#turns}}

### Transfer without a deadlock
{{code: concurrency.cpp#transfer}}

### Read much, write little; stop politely
{{code: concurrency.cpp#shared}}

{{code: concurrency.cpp#stop}}

## Interview questions
### `lock_guard`, `unique_lock`, `scoped_lock`, `shared_lock`?
Guard: simple, whole block. Unique: can be released in between, required by the condition variable. Scoped: several at once without a deadlock. Shared: several readers.

### What happens if a `std::thread` is neither joined nor detached?
Its destructor calls `std::terminate`. `std::jthread` (C++20) joins by itself.

### Mutex or atomic?
Atomic for **one** value. As soon as two values must fit together, a mutex. Two atomics together are not atomic.

### Why does `wait` need a condition?
Because of spurious wakeups, and because the notification may come **before** the waiting starts. Without a condition it would be lost.

### `std::async`: what must you know?
Without `std::launch::async` it may also run only at `get()`, in the same thread. And the destructor of its future **waits**: if you ignore the return value, everything runs one after another.

### How do you avoid deadlocks?
Always the same order, `scoped_lock`, hold briefly, call no foreign code under a lock, time limit with `try_lock_for`.

### What do the memory orders of `atomic` mean?
`seq_cst` (default): one common order for all, simplest. `release` when writing and `acquire` when reading: everything written before is visible to the reader. `relaxed`: only the value itself is atomic, enough for a statistics counter. Say: "I start with the default and change it only with a measurement."

### `promise` and `future`?
Two ends of a channel for exactly one value or exception. Promise writes, future reads, once.

### Is `static` initialisation thread-safe?
Yes since C++11 for local variables. For everything else there is `std::call_once`.

### What is `thread_local`?
Own variable per thread: random generator, buffer, counter. Not a good idea in pools for data of a request, since threads are used again.

### Which operations on a `vector` are safe with several threads?
Reading at the same time yes. As soon as one writes, no. Exception: different **elements**, as long as the size does not change.

### Semaphore, latch, barrier?
C++20: semaphore permits n at once, latch waits once for n, barrier repeatedly.

### How do you test concurrent code?
ThreadSanitizer, many repetitions with more threads than cores, start together with a barrier, invariants instead of expected order, random pauses at critical points. A green test proves nothing here, the sanitizer much more.

### What are coroutines?
Functions that can pause (`co_await`, `co_yield`). Not threads: they need something that continues them. Good for many waiting operations.

## Traps
- `if` in place of `while` or a condition when waiting.
- Passing a reference to a thread without `std::ref`.
- `volatile` for communication between threads.

## Lead angle
Ask for the ThreadSanitizer report in reviews of concurrent code, as you would for tests. "It has run for a week without an error" is a weaker argument than "no report with 20 threads".
