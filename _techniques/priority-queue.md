---
title: Heap and priority queue
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
complete binary tree in an array · parent (i−1)/2, children 2i+1 and 2i+2 · sift up, sift down · push and pop O(log n), peek O(1), build O(n) · min-heap of size k for the k **largest** · two heaps for the median · lazy deletion

## 30-second answer
A heap always gives the smallest (or largest) item in O(1) and removes or adds in O(log n). It does **not** sort everything, and that is why it is cheaper when I only need the top few. For the k largest I keep a **min-heap of size k**: its top is the weakest candidate, and it is thrown out when a better one comes. That is O(n log k) time and O(k) memory, so it works on a stream that never ends.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| k largest, k closest, top k | heap of size k |
| merge k sorted inputs | heap with one item from each |
| median of a stream | two heaps |
| always do the most urgent or cheapest next | heap as scheduler |
| shortest path with weights | heap inside Dijkstra |

### How it works inside
The tree has no gaps, so it lives in an array without pointers. Only one rule holds: a parent is not larger than its children. **Push** adds at the end and moves up. **Pop** takes the root, puts the last item there and moves it down, always towards the smaller child.

{{language-notes}}

### 1. Write a min-heap yourself
A frequent request, because the library hides all of it.

{{solution: heap}}

### 2. Kth largest element in an array (LC 215)
Min-heap of size k. At the end the top is the answer. **Quickselect** is O(n) on average, but O(n²) in the worst case.

{{solution: kth-largest}}

### 3. Top K frequent elements (LC 347)
Count, then take the k best by count. With buckets by count it is O(n).

{{solution: top-k-frequent}}

### 4. Merge k sorted lists (LC 23)
The next item is always one of k heads. A heap finds it in O(log k), so O(n log k) in total. Merging in pairs has the same cost and needs no heap, which is easier in C.

{{solution: merge-k}}

### 5. Find median from data stream (LC 295)
The lower half in a max-heap, the upper half in a min-heap, sizes equal or one more below. The median is at the tops.

{{solution: median-stream}}

### Practise next
Kth largest element in a stream (LC 703) · Last stone weight (LC 1046) · K closest points to origin (LC 973) · Task scheduler (LC 621) · Meeting rooms II (LC 253) · Reorganize string (LC 767)

## Interview questions
### Why is building a heap O(n) and not O(n log n)?
Sift down starts from the last parent. Half of the nodes are leaves and move nothing, a quarter move at most one step, and so on. The sum of these steps is below 2n.

### Heap, sorting, or quickselect for the top k?
Sorting: O(n log n), simplest, and fine for small data. Heap: O(n log k), little memory, works for streams. Quickselect: O(n) on average, needs all data in memory and changes its order.

### Why a min-heap for the k largest?
I need quick access to the **worst of the best**, because that is the one to replace. In a min-heap it is on top.

### How do you change the priority of an item that is already inside?
The library heaps have no such operation. Usual way: push the new entry and ignore the old one when it comes out (**lazy deletion**). Or write a heap that keeps the position of each item.

### Is a heap sorted?
No. Only the path from the root to each leaf is in order. Reading the array from start to end gives no sorted list. Popping everything does, and that is heapsort.

### Heap or balanced tree?
A heap is faster and smaller if only the minimum is needed. A tree can also search, delete any item and walk in order.

## Traps
- A max-heap of all n items for the top k: correct, but wastes memory.
- Comparing objects that have no order when two priorities are equal. Add a counter as the second key.
- Mixing up min and max in a library. Test with three numbers.
- Popping from an empty heap.

## Lead angle
Percentiles need this thinking. An exact p99 needs all values or a heap with the top 1%. For endless streams, tools use approximate structures such as HDR histograms or t-digest. If you say this, you connect the exercise to real performance tools.
