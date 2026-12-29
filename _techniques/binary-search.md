---
title: Binary search
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
sorted, or a yes/no condition that changes only once · halve the range · O(log n) · lower bound · half-open range · `left + (right - left) / 2` · search on the answer · invariant

## 30-second answer
Binary search halves the range in each step, so a million items need about 20 comparisons. It does not really need a sorted array. It needs a **condition that changes once**, from false to true. Then I search for the first "true". That is why it also solves "smallest speed that is fast enough": I search on the **answer**. I always write the same form, lower bound with a half-open range, and so avoid the off-by-one errors.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| sorted array, find a value or its place | lower bound |
| first or last occurrence | lower bound twice |
| rotated sorted array | one half is always sorted |
| minimum capacity, speed, time that is enough | search on the answer |
| O(log n) wanted | nearly always binary search |

### The template: first position where the condition is true
```text
left, right = 0, n            # the answer is in left..right, right itself is possible
while left < right:
    mid = left + (right - left) / 2
    if ok(mid): right = mid   # mid may be the answer, keep it
    else:       left = mid + 1
return left                   # n means: nowhere true
```
**Invariant:** everything before `left` is false, everything from `right` on is true.

{{language-notes}}

### 1. Binary search (LC 704)
Lower bound, then check whether the value is really there.

{{solution: binary-search}}

### 2. Find first and last position (LC 34)
First position of `target`, and first position of something larger, minus one.

{{solution: first-last}}

### 3. Search in rotated sorted array (LC 33)
At least one half around `mid` is sorted. If the target lies inside the sorted half, go there. Otherwise take the other one.

{{solution: rotated}}

### 4. Koko eating bananas (LC 875)
If speed `s` is enough, so is every higher speed: the condition changes once. Search the speed from 1 to the largest pile.

{{solution: min-speed}}

### Practise next
Search insert position (LC 35) · Find minimum in rotated sorted array (LC 153) · Find peak element (LC 162) · Search a 2D matrix (LC 74) · Capacity to ship packages within D days (LC 1011) · Median of two sorted arrays (LC 4)

## Interview questions
### Why `left + (right - left) / 2` and not `(left + right) / 2`?
The sum of two large `int` values can overflow. This error was in well-known libraries for years. In Python it cannot happen.

### How do you avoid an endless loop?
Each step must make the range smaller. With `left = mid + 1` and `right = mid` it always does, because `mid < right`. If you write `left = mid`, you need the upper middle.

### How do you find the last position with a condition?
First position where the **opposite** is true, minus one. One template for everything.

### When is a linear scan better?
For a few dozen items, because of the cache and branch prediction. For unsorted data that is searched only once: sorting costs more than one scan.

### How do you test a binary search?
Empty, one item, two items, target at both ends, smaller and larger than all, a gap in the middle, repeated values, and then all arrays up to length 8 compared with a linear search. This finds every off-by-one error.

### Where did you use binary search outside of an array?
`git bisect` for the commit that broke a test. Finding the highest load at which the service still meets its limit. Halving the input to find the record that causes a crash.

## Traps
- Mixing the closed and half-open forms in one function.
- Returning `left` without checking that the value is there.
- Rotated array with **duplicates**: the sorted half cannot always be seen, and the worst case is O(n).
- Searching on the answer when the condition is not monotonic.

## Lead angle
"Find the maximum load that meets the SLO" is binary search on the answer, with a five-minute test as the condition. Six steps narrow 1 to 1,000 users to about 16. Because measurements vary, repeat the runs close to the limit.
