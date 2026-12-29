### In C++
- `list<pair<K, V>>` + `unordered_map<K, list::iterator>`. `splice` moves a node in O(1), and iterators stay valid.
- `condition_variable::wait(lock, predicate)` contains the loop.
- `unique_lock` for waiting, `lock_guard` or `scoped_lock` for simple protection.
- Notify after releasing the lock if possible: the woken thread does not have to wait for it.
