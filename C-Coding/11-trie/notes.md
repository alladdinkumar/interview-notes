### In C
- `calloc` gives a node with 26 `NULL` links and `end = false` in one step.
- Each node has 26 pointers: 216 bytes on a 64-bit machine. Say this number when memory is discussed.
- Free it recursively, children first.
