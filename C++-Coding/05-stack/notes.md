### In C++
- `std::stack` is an adapter over `std::deque`. `pop()` returns nothing, so read `top()` first.
- `top()` or `pop()` on an empty stack is undefined behaviour, not an exception.
- A `std::vector` used as a stack (`push_back`, `back`, `pop_back`) is just as fast and can be indexed and reserved.
