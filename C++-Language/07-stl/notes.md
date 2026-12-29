---
title: STL containers and algorithms
priority: 1
jd: C / C++, Data structures and algorithms
---
## Keywords to say
`vector` first · capacity doubles, `reserve` · iterator invalidation · `map` tree O(log n), `unordered_map` hash O(1) on average · `deque`, `list`, `set`, `priority_queue` · `sort` is O(n log n), not stable · erase-remove, `std::erase_if` · own comparison, own hash · ranges · `string_view`, SSO

## 30-second answer
My default is **`vector`**: contiguous in memory, therefore fast, also against theory for small lists with insertion in the middle. For search by key `unordered_map`, and `map` when I need **order** or ranges. The question about **invalid iterators** matters most: when a vector grows, all pointers and iterators into it are invalid, whereas with `map` and `list` they remain. I use algorithms such as `sort`, `find_if`, `accumulate` in place of my own loops, since they say what they do. And I pass comparison functions that give a **strict order**, otherwise `sort` may crash.

## Learn
### Which container?
| Container | Access | Insert | Search | Iterators after inserting |
|---|---|---|---|---|
| `vector` | O(1) | O(1) at the end* | O(n) | invalid if it grows |
| `deque` | O(1) | O(1) at both ends | O(n) | invalid |
| `list` | O(n) | O(1) if the place is known | O(n) | stay valid |
| `set`, `map` | – | O(log n) | O(log n) | stay valid |
| `unordered_*` | – | O(1)* | O(1)*, worst O(n) | invalid on rehash |
| `priority_queue` | largest O(1) | O(log n) | – | – |

\* on average or amortised.

### Typical tasks
{{code: stl.cpp#words}}

{{code: stl.cpp#remove}}

{{code: stl.cpp#custom}}

### Growth and invalid pointers
{{code: stl.cpp#growth}}

## Interview questions
### How does `vector` grow?
If it is full, it gets memory of 1.5 or 2 times the size, moves everything and releases the old. Amortised O(1). `reserve(n)` avoids that if the size is known.

### `map` or `unordered_map`?
`map`: sorted, range queries (`lower_bound`), O(log n), stable references. `unordered_map`: usually faster, needs a hash, no order. For fewer than some 50 elements a sorted `vector` is often the quickest.

### When do iterators become invalid?
See the table. When deleting in a loop: `it = v.erase(it)` in place of `++it`.

### How do you delete all elements that meet a condition?
Since C++20 `std::erase_if(v, condition)`. Before: `v.erase(std::remove_if(…), v.end())`, because `remove_if` only moves and does not shorten.

### `push_back` or `emplace_back`?
`emplace_back` builds the element at its place from the arguments. No difference for an existing object. It also calls `explicit` constructors, so errors may slip through.

### How do you sort by your own criterion?
Comparison function that returns `true` if a comes **before** b. For equal elements it must return `false`: `<=` is undefined behaviour.

### What does `operator[]` do on a map with a missing key?
Creates it with a default value. For reading use `find`, `contains` or `at`.

### `std::sort`, `stable_sort`, `partial_sort`, `nth_element`?
Sort: O(n log n), equal elements in any order. Stable: keeps their order. Partial: only the first k. nth: the k-th element in O(n), for example the median or p99.

### How do you use your own type as a key?
`map`: `operator<` or a comparison. `unordered_map`: `operator==` and a hash.

### What is small string optimisation?
Short texts (15 or 22 characters) lie in the string itself, without the heap.

### What is `string_view`, and where is the danger?
Pointer and length, no copy. The text must live longer than the view.

### What do ranges bring?
Algorithms for whole containers, `std::ranges::sort(v)`, projections, and views that are calculated only when needed.

### What is wrong with `vector<bool>`?
Saves bits, `v[0]` returns a helper object and no reference. Use `vector<char>` or `bitset`.

## Traps
- `size() - 1` with an empty container: a huge number, since it is unsigned.
- Reference to an element kept and then `push_back`.
- `std::endl` in a loop.

## Lead angle
Percentiles are a good example in the performance interview: "for p99 I need no complete sorting, `nth_element` does it in linear time". One sentence, and it combines both fields.
