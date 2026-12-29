---
title: Subsequence problems
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
subsequence keeps the order, gaps allowed · substring is contiguous · table over two prefixes · match: diagonal + 1 · no match: best of left and above · edit distance: insert, delete, replace · LIS in O(n log n) with tails · interval table for palindromes

## 30-second answer
A **subsequence** may skip elements but keeps the order. Two texts give a table: cell (i, j) is the answer for the first i letters of one and the first j of the other. If the letters match, take the diagonal, otherwise the best neighbour. That covers longest common subsequence, edit distance and many more in O(m × n). For the longest **increasing** subsequence of one array there is a faster way with binary search, O(n log n).

## Learn
### Which word is in the question?
| Word | Meaning | Usual tool |
|---|---|---|
| Subarray, substring | Contiguous | Sliding window, prefix sum, Kadane |
| Subsequence | Order kept, gaps allowed | Dynamic programming |
| Subset | Order does not matter | Backtracking, knapsack |

### The table for two texts
`dp[i][j]` = answer for `a[:i]` and `b[:j]`. Row 0 and column 0 are the empty text.

| | "" | a | c | e |
|---|---|---|---|---|
| "" | 0 | 0 | 0 | 0 |
| a | 0 | **1** | 1 | 1 |
| b | 0 | 1 | 1 | 1 |
| c | 0 | 1 | **2** | 2 |
| d | 0 | 1 | 2 | 2 |
| e | 0 | 1 | 2 | **3** |

Only the previous row is needed, so memory is O(n).

{{language-notes}}

### 1. Longest common subsequence (LC 1143)
Match: diagonal + 1. Otherwise: the larger of above and left.

{{solution: lcs}}

### 2. Edit distance (LC 72)
Match: diagonal, no cost. Otherwise 1 + the smallest of replace (diagonal), delete (above), insert (left). First row and column: 0, 1, 2, …

{{solution: edit-distance}}

### 3. Longest increasing subsequence (LC 300)
`tails[k]` is the smallest possible last value of a rising sequence of length k + 1. Each number replaces the first tail that is not smaller, or extends the list. `tails` itself is **not** the subsequence, only its length is right.

{{solution: lis}}

### 4. Longest palindromic substring (LC 5)
Contiguous, so no table is needed: extend from each centre, for odd and even length. O(n²) time, O(1) memory.

{{solution: palindrome}}

### Practise next
Is subsequence (LC 392) · Distinct subsequences (LC 115) · Longest palindromic subsequence (LC 516) · Delete operation for two strings (LC 583) · Interleaving string (LC 97) · Russian doll envelopes (LC 354) · Number of longest increasing subsequence (LC 673)

## Interview questions
### How do you get the subsequence itself, not only its length?
Keep the whole table and walk back from the end: on a match take the letter and go diagonally, otherwise to the larger neighbour. With one row only, this information is lost.

### Why does the `tails` method work?
A smaller last value is never worse for extending later. So for each length only the smallest one matters. The list stays sorted, which allows binary search.

### Strictly rising or also equal?
Strictly: first tail **not smaller** (lower bound). Equal allowed: first tail that is **larger** (upper bound). This one word changes the result, so ask.

### Where is edit distance used?
Spell checking, "did you mean", comparing DNA, `diff` in a similar form, and in our field: finding a similar locator when an element has changed.

### How do you find the longest palindromic subsequence?
It is the longest common subsequence of the text and its reverse.

### How do you test the longest common subsequence?
One empty text, equal texts, nothing in common, one inside the other, repeated letters. A property: the result is the same with swapped inputs, and never longer than the shorter text.

## Traps
- Mixing up substring and subsequence.
- Indexes shifted by one between table and text.
- Overwriting the diagonal value in the one-row version.
- Presenting `tails` as the subsequence.

## Lead angle
Comparing an expected and a real event log is the longest common subsequence problem, and this is what a diff tool does. A smart comparison that says "event 17 is missing" saves far more time than "line 17 to 900 differ".
