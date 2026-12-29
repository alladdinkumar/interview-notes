### In C++
- `sort` is not stable, `stable_sort` is. `partial_sort` for the first k in order, `nth_element` for the kth value in O(n).
- `inplace_merge` merges two sorted neighbours.
- `ranges::sort(people, {}, &Person::name)` sorts by a member (C++20).
