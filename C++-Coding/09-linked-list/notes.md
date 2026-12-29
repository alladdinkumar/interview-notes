### In C++
- `std::list` is doubly linked, `std::forward_list` singly. `list::splice` moves nodes without copying, which is the core of an LRU cache.
- LeetCode uses raw pointers. In real code the owner would be `unique_ptr<Node>`. Then write an iterative destructor, because the recursive one overflows the stack for a long list.
- A pointer to a pointer (`Node**`) removes the need for a dummy node.
