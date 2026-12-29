---
title: Hash map and hash set
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
O(1) average lookup · trade space for time · complement · frequency count · canonical key · collision, load factor, rehash · set for "seen before" · O(n) worst case

## 30-second answer
A hash map finds a value by key in **O(1) on average**, so it replaces an inner search loop: O(n²) becomes O(n) for O(n) extra memory. I use it when the question says "have I seen this", "how many times", or "group by". The trick is choosing the **key**: the complement for two sum, the sorted letters for anagrams. In the worst case, when many keys collide, a lookup is O(n).

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| pair that adds up to a target, array not sorted | map: value → index |
| duplicates, seen before | set |
| most frequent, first unique | map: value → count |
| group things that are "the same" | map: canonical key → list |
| longest run of consecutive numbers | set, start only at the beginning of a run |

### The template
```text
seen = {}
for i, x in a:
    if what I need is in seen: answer
    seen[key(x)] = i          # insert AFTER the check, so x is not paired with itself
```

### How it works inside
Hash of the key → slot in an array. Two keys in the same slot is a **collision**, solved by a small list for each slot (**chaining**) or by trying further slots (**open addressing**). When the **load factor** (items ÷ slots) passes a limit, the table grows and everything is placed again. One insert is then O(n), but the average stays O(1).

{{language-notes}}

### 1. Two sum (LC 1)
For each number, look for `target - x` among the numbers already seen.

{{solution: two-sum}}

### 2. Group anagrams (LC 49)
Anagrams have the same letters in sorted order, so that is the key. With only a to z, 26 counts are a key that needs no sorting.

{{solution: group-anagrams}}

### 3. Longest consecutive sequence (LC 128)
Put all numbers into a set. Count upwards only from numbers that **start** a run, meaning `x - 1` is missing. Each number is visited at most twice, so it is O(n) without sorting.

{{solution: longest-consecutive}}

### 4. First unique character (LC 387)
Two passes: count, then find the first with count 1. For a small alphabet an array of 26 or 256 is the fastest map.

{{solution: first-unique}}

### Practise next
Contains duplicate (LC 217) · Valid anagram (LC 242) · Top K frequent elements (LC 347) · Valid Sudoku (LC 36) · Isomorphic strings (LC 205) · Ransom note (LC 383) · Encode and decode strings (LC 271)

## Interview questions
### How does a hash map work?
A hash function turns the key into a number, and that selects a slot. Collisions are kept in a list or moved to other slots. On lookup the slot is found by hash, and then the real key is compared. When it becomes too full, it grows and rehashes.

### When is a hash map slower than O(1)?
When many keys fall into the same slot: a poor hash function, or an attacker who chooses colliding keys. Then it is O(n). Also at the moment of rehashing. Java turns long lists into trees, which limits this to O(log n).

### Which types can be keys?
Those that do not change and have equality and hash defined consistently: equal keys must have equal hashes. If a key object changes after the insert, it can no longer be found.

### Hash map or balanced tree?
Hash map: average O(1), no order. Tree map: O(log n), sorted, with range queries and "next larger key". If I need order, minimum or a range, I take the tree.

### Two sum: what if the array is sorted, or memory is limited?
Sorted: two pointers, O(1) extra memory. Not sorted with little memory: sort first, O(n log n), but keep the original indexes if they are asked for.

### How would you test a hash map?
Insert, overwrite, delete, missing key, empty map, growth past the limit, keys that collide on purpose, deletion **inside** a chain of collisions, then random operations compared with a trusted map.

## Traps
- Inserting before checking, so an element pairs with itself.
- Saying "O(1)" without "on average".
- Sorting for the longest sequence, although O(n) was asked.
- Using a hash map for 26 letters where an array is simpler.

## Lead angle
Finding duplicates in a million log lines or test results by ID is this pattern. It is also how to compare two exports: put one side into a map and walk through the other, in O(n) and not O(n²).
