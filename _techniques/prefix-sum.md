---
title: Prefix sum and difference array
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
running total · sum of a range = P[j] − P[i] · hash map of earlier sums · start with 0 counted once · works with negative numbers · difference array for range updates · precompute once, answer in O(1)

## 30-second answer
A **prefix sum** stores the total up to each position, so the sum of any range is one subtraction, O(1) after O(n) preparation. Together with a hash map of earlier sums it counts subarrays with sum k in O(n), **also with negative numbers**, where a sliding window fails. The reverse idea is the **difference array**: many "add v to positions l to r" updates cost O(1) each, and one final pass gives the result.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| many range sums on fixed data | prefix array |
| number of subarrays with sum k | running sum + hash map |
| equal number of 0 and 1 | count 0 as −1, look for the same sum again |
| product of all others, no division | prefix from the left × prefix from the right |
| many range updates, one result | difference array |

### The template
```text
seen = {0: 1}                 # the empty prefix
total = 0
for x in a:
    total += x
    answer += seen[total - k] # earlier prefixes that leave exactly k
    seen[total] += 1
```

{{language-notes}}

### 1. Subarray sum equals K (LC 560)
A range from i to j has sum k when P[j] − P[i] = k. So count earlier prefixes equal to P[j] − k.

{{solution: subarray-sum}}

### 2. Product of array except self (LC 238)
First pass: product of everything on the left. Second pass from the right multiplies with everything on the right.

{{solution: product-except-self}}

### 3. Contiguous array (LC 525)
With 0 as −1, equal numbers of both give sum 0. The same running sum at two places means that the part between them is balanced. Store the **first** place, to get the longest.

{{solution: balanced-array}}

### 4. Car pooling (LC 1094)
Difference array: passengers get in at `from` and leave at `to`. The running sum must never exceed the capacity.

{{solution: car-pooling}}

### Practise next
Running sum of 1d array (LC 1480) · Find pivot index (LC 724) · Range sum query, immutable (LC 303) · Range sum query 2D (LC 304) · Subarray sums divisible by K (LC 974)

## Interview questions
### Why start the map with sum 0 seen once?
For subarrays that begin at index 0. Their sum is the prefix itself, and subtracting k must find the empty prefix.

### Prefix sum or sliding window?
A window needs a condition that moves one way, such as positive numbers only, and uses O(1) memory. Prefix sums work with any numbers, but need O(n) memory.

### What if the array changes between queries?
Then a prefix array costs O(n) for each update. A **Fenwick tree** or segment tree does update and query in O(log n).

### How does the 2D version work?
P[r][c] is the sum of the rectangle from the corner. A rectangle = the large one − top − left + the corner that was subtracted twice.

### Product except self: why not divide the total product?
Because of zeros: one zero makes division impossible, and two make every result 0. The question also usually forbids it.

## Traps
- Forgetting the empty prefix.
- Overwriting the first position in "longest" problems.
- Overflow of the running sum in C and C++.
- Off by one between P with n and with n + 1 entries.

## Lead angle
"How many users were active at the same time?" from a list of start and end times is a difference array: +1 at each start, −1 at each end, then the running sum. This gives the concurrency for a workload model straight from access logs.
