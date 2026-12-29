---
title: Linked list
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
dummy head · slow and fast pointer · Floyd's cycle detection · save `next` before changing it · O(1) insert at a known place, O(n) search · poor cache use · two pointers with a gap of n

## 30-second answer
A linked list inserts and removes in O(1) **if I already hold the place**, but reaching a place is O(n), and the nodes are spread in memory, so the cache helps little. Interview questions need three tools: a **dummy head** that removes the special case for the first node, **slow and fast pointers** for the middle or a cycle, and careful **reversal**: save `next`, turn the link, move on.

## Learn
### How to recognise it
| The question says | Tool |
|---|---|
| reverse, in parts or completely | three pointers: done, current, next |
| middle, cycle | slow and fast |
| nth from the end | two pointers with a gap of n |
| the head may change | dummy head |
| O(1) removal with a map | doubly linked list, as in an LRU cache |

### Array or linked list?
| | Array | Linked list |
|---|---|---|
| Access by index | O(1) | O(n) |
| Insert at the front | O(n) | O(1) |
| Insert at a known node | O(n) | O(1) |
| Memory per item | Only the item | Item + 1 or 2 pointers + allocator overhead |
| Cache | Excellent | Poor |

In practice the array wins far more often than the table suggests, because of the cache.

{{language-notes}}

### 1. Reverse linked list (LC 206)
Draw three boxes and move the pointers with a pen. Then write it.

{{solution: reverse}}

### 2. Linked list cycle II (LC 142)
Fast runs two steps, slow one. If they meet, there is a cycle. Then start again from the head with one step each: they meet at the **start** of the cycle.

{{solution: cycle-start}}

### 3. Merge two sorted lists (LC 21)
Dummy head, always take the smaller one, append the rest.

{{solution: merge-lists}}

### 4. Remove nth node from end of list (LC 19)
A leading pointer goes n steps ahead. When it reaches the end, the other stands just before the node to remove.

{{solution: remove-nth}}

### 5. Palindrome linked list (LC 234)
All tools together: find the middle, reverse the second half, compare, and restore it if the caller still needs the list.

{{solution: palindrome}}

### Practise next
Middle of the linked list (LC 876) · Reorder list (LC 143) · Add two numbers (LC 2) · Intersection of two linked lists (LC 160) · Copy list with random pointer (LC 138) · Reverse nodes in k-group (LC 25) · LRU cache (LC 146)

## Interview questions
### Why do the two pointers meet at the start of the cycle?
Let the head be `a` steps before the cycle, and the meeting point `b` steps inside it. Slow made `a + b` steps, fast twice as many, and the difference is a whole number of rounds. So `a + b` is a multiple of the cycle length. Walking `a` more steps from the meeting point ends exactly at the start, and so does walking `a` steps from the head.

### When would you really use a linked list?
Inside an LRU cache, together with a map. In kernels and allocators, where the links lie inside the objects and no memory may be allocated. For lock-free queues. For ordinary data I use an array.

### What is the advantage of a doubly linked list?
A node can be removed in O(1) without searching for the one before it. Price: one more pointer and more links to keep right.

### How do you delete a node when you only have a pointer to it?
In a singly linked list: copy the next node's value into it and delete the next one. This does not work for the last node, and it breaks pointers that others hold to the next node.

### How do you test linked list functions?
Empty, one node, two nodes, odd and even length, change at the head and at the tail. After each operation check the **length** and that the list ends, since a wrong link often creates a cycle. In C and C++, run with a memory checker.

## Traps
- Losing the rest of the list, because `next` was not saved.
- `fast.next.next` without checking `fast.next`.
- Forgetting to end the list after a rearrangement, which creates a cycle.
- Comparing **values** where the question asks for the same **node**.

## Lead angle
Explain why a linked list is slow in a benchmark although both are O(n): each step may be a cache miss of about 100 ns, while an array delivers 16 integers with one cache line. It is the easiest example of "same Big O, ten times the time".
