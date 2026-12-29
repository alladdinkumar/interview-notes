---
title: Queue, deque and monotonic queue
priority: 2
jd: Data structures and algorithms
---
## Keywords to say
FIFO · breadth-first · circular buffer · head and tail with modulo · amortised O(1) · deque: both ends · monotonic deque for window maximum · bounded queue and back pressure

## 30-second answer
A queue serves the oldest item first: breadth-first search, task processing, buffering. A **circular buffer** implements it with a fixed array and no moving of elements. A **deque** works at both ends in O(1). Its special use is the **monotonic deque**: it keeps only candidates that can still become the maximum, so the maximum of each window costs O(1) amortised, O(n) in total.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| level by level, shortest steps | queue with BFS |
| maximum or minimum of each window | monotonic deque |
| last N items, fixed memory | circular buffer |
| events in the last 5 minutes | queue, drop old ones at the front |

### Monotonic deque
```text
for i, x in a:
    drop from the back while a[back] <= x     # they can never be the maximum again
    push i to the back
    drop the front if it left the window
    front is the maximum
```

{{language-notes}}

### 1. Sliding window maximum (LC 239)
Indexes in the deque have falling values. The front is the largest one still inside the window.

{{solution: window-maximum}}

### 2. Design circular queue (LC 622)
Head and size are enough. The write position is `(head + size) % capacity`. This avoids the question of whether `head == tail` means full or empty.

{{solution: circular-queue}}

### 3. Implement queue using stacks (LC 232)
One stack for input, one for output. Move only when the output is empty.

{{solution: queue-from-stacks}}

### 4. Number of recent calls (LC 933)
Keep times in a queue, and remove those older than 3,000 ms.

{{solution: recent-calls}}

### Practise next
Implement stack using queues (LC 225) · Moving average from data stream (LC 346) · Design circular deque (LC 641) · Longest continuous subarray with absolute difference at most limit (LC 1438)

## Interview questions
### Why not use a normal list as a queue?
Removing the first element moves all others: O(n). A deque or a circular buffer does it in O(1).

### How does the monotonic deque reach O(n)?
Each index enters once and leaves once, at the back or the front. That is at most 2n operations. A heap would need O(n log n), because old elements remain inside.

### Circular buffer: how do you tell full from empty?
Store the size, or leave one place empty, or count head and tail without modulo. I prefer the size, as it is the clearest.

### What is a bounded queue, and why does it matter?
A queue with a limit. When it is full, the producer must wait, or the item is refused. This is **back pressure**. Without a limit, a slow consumer makes memory grow until the process dies, and waiting time grows invisibly before that.

### How would you make a queue thread-safe?
One lock and two condition variables: "not empty" and "not full". Always wait in a loop, because a thread can wake up without the condition being true. For exactly one producer and one consumer, a circular buffer with atomic positions works without a lock.

### How would you test a blocking queue?
Order with one producer and one consumer. No loss and no duplicate with several (sum of all items). Blocking when full and when empty, with a time limit in the test. Shutdown while a thread waits. Many repeats, with a race detector.

## Traps
- `list.pop(0)` in Python.
- Storing values instead of indexes in the monotonic deque, so nobody knows when they leave the window.
- Forgetting the front check before reading the maximum.
- An unlimited queue between a fast and a slow part.

## Lead angle
In performance work, queues explain most latency. If the arrival rate is above the service rate, the queue grows without end. When you see latency climbing at constant throughput, ask: "Where is the queue, and does it have a limit?"
