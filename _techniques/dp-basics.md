---
title: Dynamic programming, the basics
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
overlapping sub-problems · optimal substructure · state, transition, base case, order, answer · memoisation (top-down) · table (bottom-up) · rolling variables · knapsack · Kadane

## 30-second answer
Dynamic programming is recursion that **remembers**. It fits when the same small problems appear again and again, and the best answer is made of best answers of smaller parts. I always say five things: what the **state** means, the **transition**, the **base case**, the **order**, and where the **answer** is. I start with the recursion, add memory, and then turn it into a table if that is simpler. Often only the last one or two values are needed, so memory falls to O(1).

## Learn
### How to recognise it
"How many ways", "minimum or maximum", "can you reach": together with **choices** at each step that influence later ones.

| Family | State | Example |
|---|---|---|
| Line | best up to position i | House robber, climbing stairs |
| Best part ending here | best that **ends** at i | Maximum subarray |
| Unlimited knapsack | best for amount s | Coin change |
| 0/1 knapsack | reachable sums, each item once | Partition equal subset sum |
| Grid | best to reach cell r, c | Unique paths, minimum path sum |
| Two texts | first i and first j letters | Next topic |

### From recursion to table: climbing stairs
| Step | Code idea | Cost |
|---|---|---|
| Recursion | `ways(n) = ways(n-1) + ways(n-2)` | O(2ⁿ) |
| With memory | each `n` is calculated once | O(n) time and memory |
| Table | from small to large | O(n) time and memory |
| Two variables | only the last two are needed | O(n) time, O(1) memory |

{{language-notes}}

### 1. House robber (LC 198)
At each house: take it plus the best up to two before, or keep the best so far.

{{solution: robber}}

### 2. Coin change (LC 322)
`best[s]` = 1 + the smallest of `best[s − coin]`. "Always take the largest coin" is **wrong**: 6 with coins 1, 3, 4.

{{solution: coins}}

### 3. Partition equal subset sum (LC 416)
Which sums can be reached? Each number only once, so walk the sums **downwards**, or use one big integer as a set of bits.

{{solution: partition}}

### 4. Maximum subarray (LC 53), Kadane
Best part ending here: extend the previous one, or start new.

{{solution: max-subarray}}

### 5. Unique paths (LC 62)
Each cell = from above + from the left. One row is enough.

{{solution: unique-paths}}

### Practise next
Climbing stairs (LC 70) · House robber II (LC 213) · Decode ways (LC 91) · Word break (LC 139) · Minimum path sum (LC 64) · Coin change II (LC 518) · Maximum product subarray (LC 152) · Best time to buy and sell stock (LC 121)

## Interview questions
### Top-down or bottom-up?
Top-down follows the recursion, calculates only needed states and is quick to write, but it can overflow the stack. Bottom-up has no recursion, is usually faster, and allows memory to be reduced. I usually start top-down.

### Greedy or dynamic programming?
Greedy takes the best local step and never looks back. It is only right if a proof or an exchange argument exists. If a counter-example comes to mind, I use dynamic programming.

### Why are the sums walked downwards in the 0/1 knapsack?
Going upwards, a number just added could be used again in the same round. That is right for **unlimited** coins and wrong for "each only once".

### Coin change: what does "pseudo-polynomial" mean?
The cost O(coins × amount) depends on the **value** of the amount, not on its number of digits. For an amount of 10¹² the table is impossible.

### Kadane: what if all numbers are negative?
Then the largest single number is the answer. So start with the first element and not with 0, unless the empty part is allowed. Ask.

### How do you test dynamic programming code?
Smallest inputs by hand, impossible cases, and a comparison with the slow recursion for random small inputs. The recursion is easy to believe, which makes it a good oracle.

## Traps
- Writing the table before saying what a cell **means**.
- 0 as the mark for "not possible", when 0 is also a valid result.
- The wrong direction in the knapsack.
- Overflow when counting ways.

## Lead angle
Choosing tests for a limited time is a knapsack: each test has a duration and a value, and the time window is the capacity. A greedy choice by value per minute is nearly as good and easy to explain. This is a good story about theory and practice.
