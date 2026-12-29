### In C++
- `array<unique_ptr<Node>, 26>` frees all nodes by itself.
- For large alphabets use `unordered_map<char, unique_ptr<Node>>`: less memory, slower.
- `string::starts_with` exists since C++20, and `string::compare(0, n, prefix)` before that.
