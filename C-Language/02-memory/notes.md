---
title: Memory: stack, heap and allocation
priority: 1
jd: C / C++, OS / kernel internals
---
## Keywords to say
text, data, bss, heap, stack · `malloc` uninitialised, `calloc` zeroed, `realloc` may move · check for `NULL` · one `free` for each `malloc` · leak, double free, use after free, overflow · fragmentation · pool with a free list · `goto` for cleaning up · Valgrind, AddressSanitizer

## 30-second answer
A program has five areas: **text** (code), **data** (initialised globals), **bss** (zeroed globals), **heap** and **stack**. The stack is fast and automatic but small. The heap I manage myself: check every `malloc`, release each block exactly once. `calloc` sets to zero and checks the multiplication for overflow, `realloc` may move the block, and therefore the result goes into a **second** variable. For embedded or fast systems I use a **pool** with blocks of one size: constant time and no fragmentation. I find errors with AddressSanitizer or Valgrind.

## Learn
### Layout of a process
{{diagram: layout}}

### Grow an array correctly
{{code: memory.c#grow}}

### A pool: the popular design task
{{code: memory.c#pool}}

### Clean up with goto
{{code: memory.c#cleanup}}

## Interview questions
### `malloc`, `calloc`, `realloc`?
`malloc(n)`: content undefined. `calloc(count, size)`: zeroed, checks overflow. `realloc`: change the size, perhaps at another address, keeps the content.

### What is wrong with `p = realloc(p, n)`?
On failure it returns `NULL`, the old block still exists, but its address is lost: leak.

### Where do the variables lie?
Local: stack (or register). `static` and global with a value: data. Without a value: bss. `malloc`: heap. String literals: read-only area.

### Why a separate bss?
Only the size stands in the file. The system fills it with zeros at the start, so the file stays small.

### How does `free` know the size?
The allocator stores it, often directly before the block. If you write in front of or behind your block, you destroy this data, and the crash comes much later in another `malloc`.

### What is fragmentation?
External: enough free memory in total, but in small pieces. Internal: more reserved than requested. Pools of fixed size avoid the external kind.

### Should one set the pointer to `NULL` after `free`?
Helps for this one variable: `free(NULL)` is allowed. Copies of the pointer remain dangling.

### Stack overflow: causes?
Endless recursion, large local arrays, variable length arrays with input from outside.

### `malloc` in an interrupt or real-time code?
No: may block, no fixed time, may fail. Reserve at the start, or use a pool.

### How does Valgrind differ from AddressSanitizer?
Valgrind: runs the finished program in a virtual machine, 20 to 50 times slower, no rebuild. AddressSanitizer: needs building with `-fsanitize=address`, about 2 times slower, also finds overflow on the stack and in globals.

### Can `malloc` succeed and the program still die?
Yes, on Linux with overcommit: the pages are only provided at the first write. If memory is short, the OOM killer strikes.

### How do you test the error paths of `malloc`?
Replace the allocator with one that fails at the n-th call, and run the test for n = 1, 2, 3 … The example for cleaning up does exactly this.

## Traps
- Forgotten `+ 1` for the zero at the end of a string.
- `malloc(n * size)` with n from outside: overflow. Use `calloc`.
- Casting the result of `malloc` in C: unnecessary.

## Lead angle
"Fail at the n-th allocation" is a strong answer to the question about negative testing at a low level. It finds the leaks in error paths that nobody ever runs through.
