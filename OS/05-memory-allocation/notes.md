---
title: Stack, heap and allocation
priority: 2
jd: OS / kernel internals, C / C++
---
## Keywords to say
stack: automatic, per thread, a few MB · heap: free lifetime, allocator · text, data, bss, heap, mmap, stack · fragmentation, internal and external · free list, first fit, merging · arena, size classes · buddy, slab · stack overflow, guard page · use after free, double free, overflow

## 30-second answer
The **stack** holds local variables and return addresses. It grows and shrinks with the calls, is very fast and small. The **heap** is for data whose size or lifetime is known only at run time. There an **allocator** looks for a free block, divides it and later merges neighbours. **Fragmentation** means that enough memory is free but not in one piece (external), or that blocks are larger than needed (internal). Typical errors are leaks, use after free, double free and writing past the end. I find them with **AddressSanitizer** or Valgrind.

## Learn
### Layout of a process
| Area (from low to high addresses) | Content |
|---|---|
| Text | program code, read only |
| Data, BSS | global variables, set or zero |
| Heap | `malloc`, grows upwards |
| Mapped files | libraries, large blocks |
| Stack | local variables, grows downwards |
| Kernel | not accessible |

### A small allocator
First fit, divide, merge with the neighbour. Real ones add size classes and separate areas for threads.

{{code: alloc.c#alloc}}

## Interview questions
### What is the difference between stack and heap?
Lifetime, speed, size, and who frees. On the stack, allocating is moving a pointer. On the heap the allocator searches and must be safe for threads.

### What happens on a stack overflow?
The program touches the guard page below the stack, and the kernel ends it with SIGSEGV. Causes: endless recursion, large local arrays, small thread stacks.

### What is memory fragmentation, internal versus external?
Internal: 100 bytes requested, block of 128. External: 10 MB free in small holes, and 1 MB in one piece is not possible. Long-running services show it as growing RSS with constant heap use.

### How does `malloc` work?
Small sizes from lists of ready blocks per thread, medium ones from an arena, large ones (from about 128 KB) directly from the kernel by `mmap`. `free` puts blocks back in the list and only sometimes gives memory back to the system.

### How does `free` know the size?
It is in a header just before the block. That is why writing past the end often damages the next header, and the crash comes much later, somewhere else.

### What are the buddy and slab allocators?
In the Linux kernel: the buddy system manages pages in powers of two and merges neighbours. Slab caches on top of it hold many objects of the same kind, ready to use.

### Which tools find memory errors?
AddressSanitizer (about 2 times slower), Valgrind (20 to 50 times), in the kernel KASAN and Driver Verifier. Also hardware: memory tagging on ARM.

### `malloc` returned an address, but the program is killed later. Why?
Linux promises more than it has (overcommit). Only the first **write** needs a real page. If there is none, the OOM killer comes.

### `malloc`, `calloc`, `realloc`, `new`?
`calloc` gives zeros and checks the multiplication. `realloc` changes the size and may move the block. `new` also calls the constructor and must be paired with `delete`.

### Why is a garbage collector not the end of all memory problems?
Forgotten references still leak, pauses occur, and files or connections must be closed anyway.

## Traps
- `p = realloc(p, n)`: on failure the old address is lost.
- Returning the address of a local variable.
- "No crash" does not mean "no error".

## Lead angle
Build once per night with AddressSanitizer and run the normal test suite with it. It finds more serious defects per hour invested than almost any new test.
