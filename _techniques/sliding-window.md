---
title: Sliding window
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
contiguous subarray or substring · grow right, shrink left · window invariant · fixed or variable size · each element enters and leaves once · O(n) · count map · only works when growing makes it "worse" in one direction

## 30-second answer
For the best **contiguous** part of an array or string, I keep a window with two ends. The right end takes in one element per step. When the window breaks the rule, the left end moves until the rule holds again. Each element enters and leaves once, so it is O(n) and not O(n²). It needs a condition that moves in one direction: a sum window works only when no values are negative.

## Learn
### How to recognise it
| The question says | Window |
|---|---|
| maximum over k neighbours | fixed size k |
| longest substring with … | variable: shrink while the rule is **broken** |
| shortest subarray with … | variable: shrink while the rule **holds** |
| permutation or anagram inside a string | fixed size with counts |
| negative numbers and a sum | **not** a window: use prefix sums |

### The template
```text
left = 0
for right in 0..n-1:
    add a[right]
    while window is not allowed:
        remove a[left]; left += 1
    answer = max(answer, right - left + 1)    # longest
```
For the **shortest**, update the answer inside the `while`, before removing.

{{language-notes}}

### 1. Maximum average of k neighbours (LC 643)
Fixed size: add the new one, subtract the one that falls out.

{{solution: max-average}}

### 2. Longest substring without repeating characters (LC 3)
Remember the last position of each character. On a repeat **inside the window**, jump the left end behind it.

{{solution: longest-unique}}

### 3. Longest repeating character replacement (LC 424)
A window is allowed when length − count of the most frequent letter ≤ k. The highest count never needs to fall, because only a higher one can improve the answer.

{{solution: replace-letters}}

### 4. Minimum window substring (LC 76)
Count what is still missing. When nothing is missing, shrink and note the shortest window.

{{solution: min-window}}

### Practise next
Permutation in string (LC 567) · Find all anagrams in a string (LC 438) · Minimum size subarray sum (LC 209) · Max consecutive ones III (LC 1004) · Fruit into baskets (LC 904) · Sliding window maximum (LC 239)

## Interview questions
### Why is it O(n) with two nested loops?
The left end only moves forward and at most n times over the whole run. So both ends together make at most 2n steps.

### When does a sliding window not work?
When adding an element can make the window better **or** worse, for example sums with negative numbers. Then shrinking may lose the answer. Prefix sums with a hash map solve that case.

### Fixed or variable window: how do you decide?
If the size is given, fixed. If the question asks for the longest or shortest part with a property, variable.

### In the "replacement" problem, why may the highest count be out of date?
The answer only grows when a window with a **higher** count appears. An old, too high value may keep the window at its size, but it never makes the reported answer too large, because that size was really reached before.

### How do you test such a function?
Empty input, window as large as the input, no solution, all elements equal, answer at the very start and the very end, and random small inputs compared with the O(n²) version.

### Where do you use it in real systems?
Rate limiting, moving averages in monitoring, "5 errors within 10 minutes" alerts, and TCP, which sends a window of unconfirmed data.

## Traps
- Using it for a **subsequence**. A window is always contiguous.
- Moving the left end back when an old repeat lies outside the window.
- Updating the answer in the wrong place for "shortest".
- Forgetting the case without any solution.

## Lead angle
An alert such as "p95 over 300 ms for 5 minutes" is a sliding window. Explain the choice: a short window reacts fast but gives false alarms, a long one is calm but late. Many teams use both together.
