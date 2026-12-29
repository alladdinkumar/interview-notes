---
title: Sorting and selection
priority: 2
jd: Data structures and algorithms
---
## Keywords to say
divide and conquer · merge sort: stable, O(n) extra memory · quicksort: in place, O(n²) worst case, random pivot · heapsort · counting sort · stable · lower limit n log n for comparisons · quickselect · external sort

## 30-second answer
**Merge sort** always needs O(n log n), is stable, and needs O(n) extra memory. **Quicksort** is usually fastest in memory because it works in place and uses the cache well, but the worst case is O(n²), so the pivot is chosen at random. No sorting by **comparison** can beat n log n. Counting sort can, because it does not compare. In practice I use the library, and I know what it does: Python uses a stable merge-based sort, C++ `std::sort` a mix of quicksort, heapsort and insertion sort.

## Learn
### Comparison
| Method | Average | Worst | Memory | Stable |
|---|---|---|---|---|
| Insertion | O(n²) | O(n²), O(n) if nearly sorted | O(1) | Yes |
| Merge | O(n log n) | O(n log n) | O(n) | Yes |
| Quick | O(n log n) | O(n²) | O(log n) stack | No |
| Heap | O(n log n) | O(n log n) | O(1) | No |
| Counting | O(n + k) | O(n + k) | O(n + k) | Yes |

**Stable** means that equal items keep their order. This matters when you sort by name first and then by city.

{{language-notes}}

### 1. Merge sort (LC 912)
Sort both halves, then merge. While merging take the **left** one if equal: this keeps it stable.

{{solution: merge-sort}}

### 2. Quicksort
Random pivot. Three parts, smaller, equal, larger, so that many equal values do not become slow.

{{solution: quick-sort}}

### 3. Quickselect: kth smallest value
Like quicksort, but only one side is followed: n + n/2 + n/4 + … = O(n) on average.

{{solution: quick-select}}

### 4. Sort colors (LC 75)
The Dutch flag: three areas in one pass.

{{solution: sort-colors}}

### Practise next
Merge sorted array (LC 88) · Largest number (LC 179) · Kth largest element in an array (LC 215) · Sort list (LC 148) · Relative ranks (LC 506)

## Interview questions
### Which sort does your language use?
Python: a stable sort built on merging existing runs (Timsort, since 3.11 with the Powersort merge order). C++: `std::sort` is introsort, not stable, and `std::stable_sort` is merge sort. C: `qsort` promises neither the method nor stability.

### Why is n log n the limit for comparisons?
There are n! possible orders, and each comparison answers one yes/no question. So at least log₂(n!) ≈ n log₂ n comparisons are needed.

### Merge sort or quicksort?
Quicksort for arrays in memory. Merge sort for linked lists, for data on disk, when stability is needed, or when a worst case guarantee is needed.

### How do you sort a file of 100 GB with 8 GB of memory?
**External merge sort**: read parts that fit, sort each one, write them to disk, then merge all parts with a heap. The merge reads each file from start to end, which disks like.

### When is insertion sort good?
For very small arrays, about 16 elements, and nearly sorted ones. That is why the library versions use it for small parts.

### How do you test a sort function?
Two properties: the result is in order, **and** it has the same elements as the input. The second one is often forgotten. Inputs: empty, one, sorted, reversed, all equal, repeated values. Test stability with pairs.

## Traps
- The first element as pivot: sorted input gives O(n²).
- `return a - b` in a C comparison: overflow.
- A comparison with `<=` in C++: undefined behaviour.
- Sorting everything to get the smallest five.

## Lead angle
Give a tester's view: "I would check order and the same set of elements with random data, and measure time for sorted, reversed and equal input." That one sentence shows more seniority than writing quicksort from memory.
