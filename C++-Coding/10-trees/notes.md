### In C++
- Pass `const Node*` when the function only reads.
- Use `long long` or pointers to the limiting nodes for the range check, since `INT_MIN` can be a real value.
- In your own code, children are `unique_ptr<Node>`. Interview platforms use raw pointers.
