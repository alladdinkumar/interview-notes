### In C++
- `std::queue` is an adapter over `std::deque`. `front()` reads and `pop()` returns nothing.
- `std::deque` has O(1) at both ends and index access, but its memory is not one block.
- `front()` or `pop()` on an empty queue is undefined behaviour.
