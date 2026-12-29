---
title: Trie, the prefix tree
priority: 3
jd: Data structures and algorithms
---
## Keywords to say
prefix tree · one node for each letter · path from the root is a prefix · end mark · O(length of the word), independent of the number of words · autocomplete · memory heavy · alternative: sorted list with binary search

## 30-second answer
A trie stores words letter by letter, and words with the same beginning share the same path. Insert and search cost O(length of the word), however many words there are. Its strength over a hash map is everything about **prefixes**: autocomplete, "starts with", wildcards, longest matching prefix as in IP routing. The price is memory, because each node needs links to its children.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| starts with, autocomplete | trie |
| find many words in a grid | trie + backtracking |
| word with wildcards | trie + recursion |
| longest matching prefix | trie |
| only "is the word there?" | a hash set is enough |

### Which structure for prefixes?
| | Trie | Sorted array + binary search | Hash set |
|---|---|---|---|
| Is the word there? | O(L) | O(L log n) | O(L) |
| Words with this prefix | O(L + results) | O(L log n + results) | Not possible directly |
| Adding words | O(L) | O(n) | O(L) |
| Memory | High | Low | Medium |

{{language-notes}}

### 1. Implement trie (LC 208)
Search and "starts with" are the same walk. Only the **end mark** makes the difference.

{{solution: trie}}

### 2. Design add and search words (LC 211)
A dot means any letter: try all children. The cost can grow to 26 per dot.

{{solution: wildcard}}

### 3. Search suggestions system (LC 1268)
The first three words in alphabetical order for each typed letter. Two good ways: walk the trie in alphabetical order, or sort the words and use binary search. For a fixed list the second is shorter.

{{solution: suggest}}

### Practise next
Word search II (LC 212) · Longest common prefix (LC 14) · Replace words (LC 648) · Maximum XOR of two numbers (LC 421)

## Interview questions
### Trie or hash map?
For exact lookup the hash map: less memory and faster in practice. For prefixes, order or wildcards the trie.

### How do you reduce the memory?
Children in a small map in place of 26 pointers, merge chains with only one child into one edge (**radix tree**), or share equal endings too. For a fixed list use a sorted array.

### How do you delete a word?
Remove the end mark. Then, on the way back, delete nodes that have no children and no end mark. Other words that share the path must stay.

### Where are tries used in practice?
Autocomplete, spell checking, IP routing by longest prefix, routes in web frameworks, and prefix caching in LLM servers, where equal beginnings of prompts share their computed state.

### How do you test it?
A word that is a prefix of another one ("app" and "apple") in both insert orders, search for a pure prefix, empty string, deletion of the shorter and the longer word, letters outside a to z.

## Traps
- Forgetting the end mark, so every prefix counts as a word.
- An index such as `c - 'a'` for capital letters or accents: outside the array.
- Saying O(1). It is O(length).

## Lead angle
For an autocomplete feature, talk about latency first: a suggestion is only useful within about 100 ms, so measure p95 for one typed letter, where the number of results is largest. That is the test case that others forget.
