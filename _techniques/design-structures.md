---
title: Design a data structure
priority: 1
jd: Data structures and algorithms, OOP and design patterns
---
## Keywords to say
combine two structures · hash map + doubly linked list = LRU · hash map + array = random access and O(1) delete · swap with the last · binary search on time · mutex and condition variable · wait in a loop · eviction · invariants

## 30-second answer
"Design a structure with these operations in O(1)" nearly always means **combining two structures**, where each one covers the weakness of the other. A map finds things quickly but has no order. A linked list keeps the order but cannot search. Together they are an LRU cache. I write down the operations with their wanted cost, choose the structures, name the **invariant** that must hold after each operation, and then write the code. The invariant is also my best test.

## Learn
### Which combination?
| Wanted | Combination |
|---|---|
| get and put in O(1), drop the least recently used | map + doubly linked list |
| insert, delete, random element in O(1) | map + array, delete by swapping with the last |
| value at a given time | map + sorted list + binary search |
| minimum in O(1) on a stack | stack with the minimum in each entry |
| median of a stream | two heaps |
| hand over between threads | queue + mutex + condition variables |

{{language-notes}}

### 1. LRU cache (LC 146)
The map leads to the node, and the list keeps the order of use. Each access moves the node to the front. When the cache is full, the last one goes, and it must be removed from the **map as well**.

{{solution: lru}}

### 2. Insert, delete, getRandom in O(1) (LC 380)
The array gives a random element, the map says where a value is. For deletion the **last** element moves into the gap.

{{solution: random-set}}

### 3. Time based key-value store (LC 981)
Times arrive in rising order, so each list is sorted already. Search for the last entry that is not later than the wanted time.

{{solution: time-store}}

### 4. Blocking queue
The most frequent concurrency task. One lock, two conditions: "not empty" and "not full". Wait **in a loop**, and wake the other side.

{{solution: blocking-queue}}

### Practise next
LFU cache (LC 460) · Design HashMap (LC 706) · Design Twitter (LC 355) · Snapshot array (LC 1146) · Implement queue using stacks (LC 232) · Design hit counter (LC 362)

## Interview questions
### Why a doubly linked list in the LRU cache?
To remove a node from the middle in O(1), I need its predecessor. In a singly linked list I would have to search for it.

### How do you make the LRU cache thread-safe?
Simplest: one mutex around each operation. Even `get` changes the order, so a read lock is **not** enough. For high load: split into several caches by hash of the key, each with its own lock, or use an approximate order.

### LRU or LFU?
LRU drops what was not used for the longest time, and adapts quickly. LFU drops what is used least often, and protects popular items, but old popular items stay too long. One full scan through all data ruins an LRU cache.

### Why wait in a loop with a condition variable?
A thread can wake up without a signal (**spurious wakeup**), or another thread may have taken the item first. So the condition must be checked again.

### How do you stop consumers cleanly?
A `closed` flag under the same lock, wake **all** waiting threads, and let consumers finish what is still in the queue. Alternatively put one special end item per consumer.

### How do you test an LRU cache?
Capacity 1, reading makes an item recent, overwriting an existing key keeps the size, eviction order, a key that was evicted and comes back. Then random operations compared with a slow list version, checking after every step that map and list have the same size.

### How do you test the blocking queue?
Several producers and consumers: each item arrives exactly once. The size never passes the limit. A consumer on an empty queue really waits and is released by `close`. All with time limits, so that a deadlock fails the test instead of hanging it.

## Traps
- Evicting from the list and forgetting the map.
- Deleting in the random set when the value **is** the last element: update the map in the right order.
- `if` in place of `while` around the wait.
- Signalling without holding or having held the lock while the state changed.

## Lead angle
Caches are a frequent source of defects: old values, wrong key, missing invalidation, a stampede when a popular entry expires. When you explain the LRU cache, add how you would test it in production: hit rate, evictions, and latency for a miss.
