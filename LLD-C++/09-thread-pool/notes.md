---
title: Thread pool
priority: 1
jd: C / C++, OS / kernel internals
---
## Keywords to say
fixed threads, one queue · mutex + condition variable, always with a condition · `packaged_task`, `future` · exceptions through the future · shutdown: finish or discard · bounded queue = backpressure · number of threads: cores, or cores × (1 + wait/work) · deadlock when a task waits for a task · work stealing

## 30-second answer
Starting a thread costs time and memory, so a pool keeps some ready. They wait at a **condition variable** for work in a queue. `submit` packs the function into a `packaged_task` and returns a **future**, through which result **and exceptions** reach the caller. At shutdown I set a flag, wake all, and they finish the queue. The size depends on the kind of work: for calculating the number of cores, for waiting many more. The trap is a task that waits for another task in the same pool: if all threads wait, nothing moves.

## Learn
### Draw it
{{diagram: pool}}

### The code
{{code: pool.cpp#pool}}

### Use
{{code: pool.cpp#use}}

## Interview questions
### Why a condition variable and not a loop that checks?
A loop burns a core or, with `sleep`, reacts late. The condition variable lets the thread sleep and wakes it on purpose.

### What is a spurious wakeup?
`wait` can return without a `notify`. So always with a condition: `wait(lock, condition)` checks again.

### `notify_one` or `notify_all`?
One new task: `notify_one`. Shutdown: `notify_all`, all must notice.

### Where does an exception in a task go?
`packaged_task` catches it and stores it in the future. `get()` throws it again. Without that, `std::terminate` ends the program.

### How many threads?
Calculating: number of cores. Waiting (network, disk): cores × (1 + waiting time / working time). Example 8 × (1 + 90/10) = 80. Then measure.

### What is the deadlock with nested tasks?
Pool with 2 threads, both run tasks that wait for subtasks in the same queue. Nobody is left to run them. Ways out: do not wait in tasks, own pool, or help with the queue while waiting.

### Why limit the queue?
Otherwise it grows without an end under overload, and the latency with it. Limited: wait, refuse, or the caller runs the task itself.

### What is work stealing?
Each thread has its own queue and takes from others when it is empty. Less competition for the lock, good for many small tasks.

### How would you add priorities or delays?
`priority_queue` instead of `queue`, for delays sorted by time with `wait_until`. Watch out for starvation of low priority.

### How do you test a thread pool?
10,000 tasks, each exactly once. Exceptions arrive. Shutdown with a full queue, with an empty one, and immediately after the start (repeat 1,000 times). `submit` after shutdown refused. ThreadSanitizer. Does it really work in parallel? N tasks that meet at a barrier.

## Traps
- Lock held during the execution of the task: then only one runs at a time.
- Forgetting to `join` in the destructor.
- Condition checked with `if` instead of `while`.

## Lead angle
Load generators, test runners and crawlers are thread pools at their core. Ask about **queue time** as a metric: the time a task waits before it starts shows overload much earlier than the CPU does.
