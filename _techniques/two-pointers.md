---
title: Two pointers
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
sorted array · move the pointer that can improve the answer · each pointer moves at most n steps · O(1) extra space · read and write pointer · skip duplicates · proof by elimination

## 30-second answer
Two indexes walk through the data and never go back, so a double loop becomes O(n) with O(1) memory. There are two forms: **from both ends** towards the middle, usually on sorted data, and **read and write** in the same direction, to change an array in place. I must be able to say **why** a pointer may move: every pair that I skip cannot be better than what I have already seen.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| sorted, pair or triple with a sum | both ends |
| palindrome, reverse | both ends |
| remove or move in place | read and write pointer |
| area between two walls | both ends, move the **shorter** |
| merge two sorted arrays | one pointer in each |

### The template
```text
left, right = 0, n - 1
while left < right:
    look at a[left], a[right]
    if too small: left += 1       # a[left] is too small with every other partner
    elif too big: right -= 1
    else: answer
```

{{language-notes}}

### 1. Two sum II, sorted input (LC 167)
If the sum is too small, only a larger left value can help.

{{solution: two-sum-sorted}}

### 2. 3Sum (LC 15)
Sort. Fix the first number, then solve two sum on the rest. Skip equal values on both levels, so that no triple comes twice. O(n²).

{{solution: three-sum}}

### 3. Container with most water (LC 11)
Area = width × shorter wall. Moving the **taller** wall can never help, because the width falls and the height is still limited by the shorter one. So move the shorter.

{{solution: most-water}}

### 4. Remove duplicates from sorted array (LC 26)
The read pointer visits everything. The write pointer marks the end of the finished part.

{{solution: remove-duplicates}}

### 5. Trapping rain water (LC 42)
Water above a bar = min(highest on the left, highest on the right) − its height. Work on the side with the lower maximum: its water level is already certain.

{{solution: trap-water}}

### Practise next
Move zeroes (LC 283) · Valid palindrome (LC 125) · Squares of a sorted array (LC 977) · Merge sorted array (LC 88) · Sort colors (LC 75) · 3Sum closest (LC 16) · 4Sum (LC 18)

## Interview questions
### Why is it correct to skip so many pairs?
In a sorted array, when `a[left] + a[right]` is too small, `a[left]` is too small with **every** smaller partner too. So the whole row of pairs can be thrown away at once. Each step removes one row or column, so there are at most n steps.

### Two pointers or a hash map for two sum?
Sorted, or sorting allowed: two pointers with O(1) memory. Not sorted and the original indexes are needed: hash map with O(n) time and memory.

### Why is 3Sum not faster than O(n²)?
One loop for the first number and a linear pass for the rest. Sorting costs O(n log n), which is smaller. No essentially faster general solution is known.

### How do you avoid duplicate triples without a set?
After sorting, equal values are neighbours. Skip the first number if it equals the one before it. After a hit, move past equal values on the left side.

### Trapping rain water: which solutions do you know?
Brute force O(n²). Arrays with the maximum from the left and right: O(n) time and memory. Two pointers: O(n) time, O(1) memory. A monotonic stack also works, layer by layer.

## Traps
- Using it on unsorted data without saying so.
- `left <= right` where a pair needs two different elements.
- Moving both pointers for equal heights is allowed, but be ready to explain it.
- Forgetting to skip duplicates in the inner loop.

## Lead angle
Comparing two sorted result files line by line to find missing and additional records is the merge form of this pattern. It needs almost no memory, so it works for files that are larger than the machine's memory.
