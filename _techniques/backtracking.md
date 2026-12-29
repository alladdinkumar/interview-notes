---
title: Backtracking
priority: 2
jd: Data structures and algorithms
---
## Keywords to say
choose, explore, undo · decision tree · all combinations, permutations, subsets · prune early · start index avoids repeats · skip equal values on the same level · 2ⁿ subsets, n! permutations

## 30-second answer
Backtracking builds a solution step by step and goes back when it cannot work: **choose, explore, undo**. I use it when **all** solutions are asked for, or when no smarter rule exists and the input is small. I describe the decision tree first: what is decided on each level, and which choices are allowed. **Pruning** decides about the speed: stop as early as possible.

## Learn
### How to recognise it
| The question says | Choices on each level |
|---|---|
| all subsets | take it or not |
| all combinations with a sum | next number from the start index on |
| all permutations | every number not used yet |
| place without conflict (queens, Sudoku) | each allowed place |
| find a path in a grid | four directions |

A small limit such as n ≤ 20 is a strong hint.

### The template
```text
def go(state):
    if complete: save a COPY; return
    for choice in allowed choices:
        make the choice
        go(next state)
        undo the choice
```

### How many are there?
| | Count | n = 10 |
|---|---|---|
| Subsets | 2ⁿ | 1,024 |
| Permutations | n! | 3,628,800 |
| Pairs | n(n−1)/2 | 45 |

{{language-notes}}

### 1. Subsets (LC 78)
Each node of the tree is a solution. The start index stops `[2,1]` from appearing after `[1,2]`.

{{solution: subsets}}

### 2. Permutations (LC 46)
Swap each remaining number to the front, continue, swap back. No "used" list needed.

{{solution: permutations}}

### 3. Combination sum (LC 39)
A number may be used again, so continue with the **same** index. Sorted numbers allow stopping as soon as one is too large.

{{solution: combination-sum}}

### 4. Word search (LC 79)
Mark the cell while it is on the path, and restore it afterwards.

{{solution: word-search}}

### 5. N-Queens (LC 51)
One queen per row. Columns and both diagonals are marks: `r + c` is equal on one diagonal, `r − c` on the other.

{{solution: queens}}

### Practise next
Subsets II (LC 90) · Letter combinations of a phone number (LC 17) · Generate parentheses (LC 22) · Palindrome partitioning (LC 131) · Permutations II (LC 47) · Sudoku solver (LC 37)

## Interview questions
### What is the difference between backtracking and brute force?
Brute force creates every complete candidate and checks it. Backtracking checks **partial** candidates and drops whole branches at once.

### Backtracking or dynamic programming?
If all solutions are wanted: backtracking. If only the number or the best value is wanted and the same sub-problems return: dynamic programming.

### How do you avoid duplicates when the input has equal numbers?
Sort. On one level, skip a value that equals the previous one on the **same** level: `if i > start and a[i] == a[i-1]: continue`.

### What is the complexity?
Number of nodes in the tree × work per node. Subsets: O(n · 2ⁿ), permutations: O(n · n!). Copying each result is the factor n.

### How do you test such code?
Count first: subsets of n numbers must be 2ⁿ, eight queens have 92 solutions. Then no duplicates, each result satisfies the rule, and n = 0 gives one empty subset.

## Traps
- Saving a reference to the list and not a copy: at the end all results are empty.
- Forgetting to undo on **every** way out, including an early return.
- Starting at 0 on each level: gives the same combination in several orders.
- Checking for conflicts only at the end.

## Lead angle
All combinations of browser, system, language and role explode in the same way. **Pairwise testing** is the practical answer: most defects need at most two factors together, so covering every pair cuts thousands of combinations to a few dozen.
