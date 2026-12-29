### In C++
- `priority_queue<int>` is a **max**-heap. Min-heap: `priority_queue<int, vector<int>, greater<>>`.
- The comparison says "a comes **after** b", so for a min-heap by `val` write `a->val > b->val`.
- `nth_element` is the library's quickselect: O(n) on average.
- `top()` and `pop()` on an empty queue are undefined behaviour.
