---
title: Stack and monotonic stack
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
LIFO · monotonic stack · next greater element · amortised O(n) · each element pushed and popped once · matching pairs · store indexes, not values · sentinel

## 30-second answer
A stack gives back the most recent unfinished thing first. I use it when the newest item must be resolved before older ones: matching brackets, undo, nested structures, expression evaluation. A **monotonic stack** keeps its items in sorted order and finds the next greater or smaller element for every position in O(n), because each index is pushed once and popped at most once.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| valid, balanced, nested, matching | plain stack |
| next / previous greater or smaller | monotonic stack |
| evaluate an expression, decode a nested string | stack of values, or of saved state |
| largest rectangle, how far each bar reaches | monotonic stack of indexes |
| undo, back button, most recent | plain stack |

### The template
For "next greater element", keep indexes whose answer is still unknown. Their values decrease from bottom to top. When a bigger value arrives it answers everything smaller than it, so those are popped.

```text
for i in 0..n-1:
    while stack not empty and a[stack.top] < a[i]:
        answer[stack.pop] = i        # a[i] is the next greater
    stack.push(i)
# whatever is left has no next greater element
```

- Next **greater**: pop while the top is smaller. Next **smaller**: pop while the top is larger.
- Use `<` or `<=` on purpose: it decides what happens to equal values.

**Complexity:** O(n) time, O(n) space. The inner loop looks like O(n²) but it only pops, and there are at most n pops in total.

{{language-notes}}

### 1. Valid parentheses (LC 20)
Push every opening bracket. A closing bracket must match the top. At the end the stack must be empty.

{{solution: valid-parentheses}}

### 2. Min stack (LC 155)
Get the minimum in O(1) by storing, next to each value, the minimum at that depth.

{{solution: min-stack}}

### 3. Daily temperatures (LC 739)
Next greater element, but the answer is the distance `i - popped`.

{{solution: daily-temperatures}}

### 4. Largest rectangle in histogram (LC 84)
Keep indexes with increasing heights. When a shorter bar arrives, the popped bar's rectangle ends here. Its left edge is just after the new top. A final bar of height 0 empties the stack.

{{solution: largest-rectangle}}

### 5. Evaluate reverse Polish notation (LC 150)
Push numbers. An operator pops the right operand first, then the left.

{{solution: eval-rpn}}

### Practise next
Next greater element II, circular (LC 503) · Decode string (LC 394) · Basic calculator (LC 224) · Asteroid collision (LC 735) · Remove K digits (LC 402) · Trapping rain water (LC 42) · Car fleet (LC 853)

## Interview questions
### Why is a monotonic stack O(n) when it has a loop inside a loop?
Count pops, not iterations. Every index is pushed exactly once, so it can be popped at most once. Across the whole run the inner loop body executes at most n times, so the total is O(n). This is amortised analysis: one step may cost n, but the average is constant.

### Why store indexes instead of values?
An index gives me the value through the array and also the position, which I need for distances and widths. With values alone I could not compute "how many days" or "how wide".

### How would you build a queue from two stacks?
Push onto an *in* stack. To dequeue, if the *out* stack is empty, move everything from *in* to *out*, which reverses the order, then pop *out*. Each element moves once, so the cost is O(1) amortised.
**Follow-up:** the worst single dequeue is O(n), which matters for latency-sensitive code.

### When is recursion the same as a stack, and why prefer an explicit one?
Recursion uses the call stack. An explicit stack avoids stack overflow on deep input, for example a degenerate tree of a million nodes, and lets me pause and resume. Python's default recursion limit is 1000, so this comes up quickly there.

### How would you test a stack implementation?
Empty pop and peek, one element, push then pop order, growth past the initial capacity, duplicates, and the minimum after popping the current minimum. Then a property test: run random operations against a trusted list and compare after every step.

## Traps
- Popping or peeking without checking for empty.
- Forgetting what is left on the stack at the end, such as unmatched opening brackets.
- Swapping operands in subtraction and division.
- Using `<=` where `<` was needed when values repeat.

## Lead angle
Stacks show up in the work itself: a flame graph is a picture of sampled call stacks, and matching "start" and "end" events in a log to find requests that never finished is the bracket problem. Say this. It shows you connect the exercise to diagnosing real systems.
