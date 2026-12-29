---
title: LRU cache
priority: 1
jd: Data structures and algorithms, OOP and design patterns
---
## Keywords to say
hash map + doubly linked list · O(1) for both · `splice` moves without copying · iterator stays valid · evict at the back · thread safety: reading also changes · shards against waiting · LFU, TTL · hit rate

## 30-second answer
Two structures together: a **doubly linked list** keeps the order of use, the **hash map** finds the node by key. On `get` I move the node to the front, on `put` with a full cache I remove the last one. Both take **constant time**. In C++ `std::list` with `splice` does this without copying, and the iterators in the map stay valid. For several threads, note that **`get` changes the order** as well, so a read lock is not enough. If the one lock becomes the bottleneck, I divide the cache into shards by hash.

## Learn
### Draw it
{{diagram: lru}}

### The code
{{code: lru.cpp#lru}}

### With several threads
{{code: lru.cpp#sharded}}

## Interview questions
### Why not only a map with a time stamp?
Finding the oldest would then take O(n), or O(log n) with a sorted structure. The list gives it at once.

### Why does the list also store the key?
When the last node is removed, its entry in the map must be deleted too, and for that I need the key. The classic mistake.

### Why `std::list` and not `std::vector`?
Moving within a vector shifts all and makes iterators invalid. With `splice` only pointers change.

### Can I use a `shared_mutex` so that reading runs in parallel?
Not with exact LRU, since reading moves the node. Ways out: shards, or an approximate method such as CLOCK, where reading sets only one bit.

### How do you extend it with an expiry time?
Time with each entry, checked when reading. Additionally clear away occasionally, otherwise dead entries occupy space. Clock passed in from outside for tests.

### LRU or LFU?
LRU: recently used. Weak against a single large scan that displaces everything. LFU: often used, but old favourites stay for ever without ageing. Modern caches combine (for example W-TinyLFU).

### How do you implement LFU in O(1)?
Map key → node, map frequency → list of nodes, and the smallest frequency. When used, a node moves to the list of the next frequency.

### What memory does it need per entry?
Value plus key twice, two pointers of the list, node of the map: easily 80 to 100 bytes extra. For small values that is more than the value itself.

### Which tests do you write?
Capacity 1, update of an existing key (no eviction, but moved to the front), `get` changes the order, missing key, capacity 0. Then **random operations against a simple, slow model**. With threads: size never above capacity, run with ThreadSanitizer.

### How do you measure whether it is good?
Hit rate with recorded real accesses, p99 of `get` under parallel load. Compare with the hit rate of the optimal algorithm (Belady) as an upper limit.

## Traps
- `get` without moving to the front.
- Updating an existing key when full and evicting someone for it.
- Returning a reference to a value which another thread evicts at that moment.

## Lead angle
Show the test against the model without being asked: twenty lines, thousands of cases, and it finds errors that nobody would think of. This technique can be transferred to nearly every data structure.
