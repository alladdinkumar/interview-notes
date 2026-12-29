---
title: Greedy and intervals
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
sort by start or by end · overlap: a.start < b.end and b.start < a.end · merge · earliest end first · exchange argument · sweep line · farthest reach · greedy needs a proof

## 30-second answer
A greedy algorithm takes the best step now and never goes back. It is short and fast, but only right if I can argue **why** the local choice never hurts. Interval questions are the classic case. For **merging** I sort by **start**. For keeping the most non-overlapping intervals I sort by **end**, because the one that ends first leaves the most room. For "how many at once" I sweep over the starts and ends.

## Learn
### How to recognise it
| The question says | Sort by | Idea |
|---|---|---|
| merge overlapping | start | extend the last one |
| remove as few as possible, attend the most | end | keep the earliest end |
| how many rooms at once | start and end separately | sweep |
| insert one interval | already sorted | before, merge, after |
| can you reach the end | no sorting | farthest reach so far |

### Do two intervals overlap?
`a.start < b.end and b.start < a.end`. With `<=`, touching ends also count. **Ask** whether [1,2] and [2,3] overlap.

{{language-notes}}

### 1. Merge intervals (LC 56)
Sort by start. If the next one begins before the last one ends, extend the end to the **larger** of the two.

{{solution: merge-intervals}}

### 2. Non-overlapping intervals (LC 435)
Fewest removals = total − most that can be kept. Take by earliest end.

{{solution: keep-most}}

### 3. Meeting rooms II (LC 253)
Sort starts and ends separately. Each start before the earliest open end needs a new room.

{{solution: rooms}}

### 4. Jump game II (LC 45)
Think in rings as in BFS: the current jump covers up to `end`. When you arrive there, one more jump is needed, and it reaches as far as the best found so far.

{{solution: jumps}}

### Practise next
Insert interval (LC 57) · Jump game (LC 55) · Gas station (LC 134) · Minimum number of arrows to burst balloons (LC 452) · Partition labels (LC 763) · Task scheduler (LC 621) · Candy (LC 135)

## Interview questions
### Why sort by end for the most non-overlapping intervals?
**Exchange argument:** take any best solution. Replace its first interval by the one with the earliest end. It ends no later, so everything after still fits, and the count is the same. So the greedy choice is always part of some best solution.

### Why not sort by start or by length there?
By start: one very long early interval blocks everything. By length: a short one in the middle can block two others.

### How do you know that greedy is correct?
Look for a counter-example with three or four elements. If none is found, try the exchange argument. If neither works, use dynamic programming.

### Meeting rooms: heap or sweep?
Heap with the end times of the open rooms: also says **which** room is free. Two sorted arrays: shorter, only the count. Both O(n log n).

### How do you test interval code?
Empty, one interval, touching ends, one inside another, equal intervals, unsorted input, all overlapping, none overlapping.

## Traps
- On merging, taking the end of the second interval: wrong when it lies **inside** the first.
- `<` or `<=` not clarified.
- Sorting by start for "keep the most".
- Greedy for coin change with any coins.

## Lead angle
Maintenance windows, bookings of test devices and overlapping test runs are interval problems. "How many devices do we need so that no run waits?" is meeting rooms II, and with real pipeline data you can answer it in ten lines and support a budget request.
