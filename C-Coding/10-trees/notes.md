### In C
- A tree owns its nodes. Free it in post-order: both children first, then the node.
- Return results through pointers or a small struct, since a function returns only one value.
- For level order, a queue as an array of n pointers is enough, because each node enters once.
