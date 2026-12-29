---
title: Binary trees and search trees
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
recursion: what do I need from my children? · pre-order, in-order, post-order · level order with a queue · in-order of a BST is sorted · pass limits down · height O(log n) only when balanced · base case: empty tree

## 30-second answer
Most tree questions are one recursive function. I ask two things: **what does each child return to me**, and **what do I return to my parent**. The base case is the empty tree. If information flows from top to bottom, such as allowed limits, I pass it as a parameter. For "level by level" I use a queue. A **search tree** adds an order, so in-order traversal is sorted and search is O(height), which is O(log n) only while the tree is balanced.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| depth, diameter, balanced, sum | post-order: children first |
| level, right side view, minimum depth | level order with a queue |
| kth smallest, valid, sorted order in a BST | in-order |
| copy, serialise | pre-order with marks for empty |
| common ancestor | post-order: which side found something? |

### The template
```text
def solve(node):
    if node is empty: return neutral value
    left, right = solve(node.left), solve(node.right)
    update the global answer with left, right, node
    return what the parent needs
```
**Complexity:** each node once, O(n). Memory O(height) for the call stack: O(log n) balanced, O(n) for a chain.

{{language-notes}}

### 1. Diameter of binary tree (LC 543)
The longest path through a node = depth left + depth right. The function returns the **depth**, and the answer is updated on the side. Many tree questions have this form.

{{solution: diameter}}

### 2. Binary tree level order traversal (LC 102)
At the start of each round, everything in the queue is exactly one level.

{{solution: level-order}}

### 3. Validate binary search tree (LC 98)
Comparing with the direct children is **not** enough. Pass down the allowed range.

{{solution: valid-bst}}

### 4. Lowest common ancestor (LC 236)
If both sides found something, this node is the answer. Otherwise pass up the side that found something.

{{solution: common-ancestor}}

### 5. Kth smallest element in a BST (LC 230)
In-order visits values in rising order. Stop at the kth.

{{solution: kth-smallest}}

### Practise next
Maximum depth (LC 104) · Invert binary tree (LC 226) · Same tree (LC 100) · Balanced binary tree (LC 110) · Path sum (LC 112) · Binary tree right side view (LC 199) · Construct binary tree from preorder and inorder (LC 105) · Serialize and deserialize binary tree (LC 297) · Binary tree maximum path sum (LC 124)

## Interview questions
### What are the traversals good for?
Pre-order (node, left, right): copying and writing out. In-order (left, node, right): sorted output of a search tree. Post-order (left, right, node): when children must be finished first, for example deleting or adding sizes. Level order: shortest distance from the root.

### Why can a search tree become slow?
Inserting sorted values makes a chain, and search becomes O(n). **Balanced** trees such as red-black or AVL turn parts of the tree and guarantee O(log n). `std::map` and Java's `TreeMap` are usually red-black trees.

### Why do databases use B-trees and not binary trees?
A B-tree node has hundreds of keys and fits a disk page. So a billion entries need only about four levels, and four page reads.

### Recursion or iteration?
Recursion is shorter and clearer. For very deep trees it can overflow the stack. Then I use my own stack, or say that the height is limited.

### How do you delete a node from a search tree?
No child: remove it. One child: put the child in its place. Two children: take the smallest value of the right side, put it here, and delete it there.

### How do you test tree functions?
Empty tree, one node, only left children, only right children, full tree, equal values, minimum and maximum integers as values. Then random trees compared with a simple version, for example in-order into a list.

## Traps
- Checking a search tree only against direct children.
- `INT_MIN` and `INT_MAX` as limits when these values can occur in the tree.
- Counting nodes when the question wants edges, or the other way round.
- Calling `depth()` again inside each node: O(n²) for a chain.

## Lead angle
Trees are everywhere in our work: the DOM, a JSON document, a file system, a test suite, a trace with spans. "Find the slowest child on each level of the trace" is a tree walk, and that is a good example to mention.
