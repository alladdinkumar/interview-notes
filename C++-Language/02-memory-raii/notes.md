---
title: Memory and RAII
priority: 1
jd: C / C++, OS / kernel internals
---
## Keywords to say
stack, heap, static · RAII: acquire in the constructor, release in the destructor · destructor runs on an exception too · rule of 0, 3, 5 · leak, double free, use after free, dangling · order: destroyed in reverse · AddressSanitizer, Valgrind · never throw in a destructor

## 30-second answer
**RAII** is the most important idea in C++: a resource belongs to an object. The constructor gets it, the **destructor** releases it, and that runs automatically at the end of the block, **also with `return` or an exception**. This applies to memory, files, locks and connections. So I write no `delete`, but use containers and smart pointers. If a class needs no own destructor, this is the **rule of zero**. If it does, I must think about all five: destructor, copy and move, each as constructor and assignment.

## Learn
### RAII for any resource
{{code: raii.cpp#guard}}

{{code: raii.cpp#order}}

### Rule of five, written once
Exercise for the interview. In real code `std::vector<char>` would do all of it.

{{code: raii.cpp#buffer}}

### Finding errors
| Error | Meaning | Tool |
|---|---|---|
| Leak | never released | LeakSanitizer, Valgrind |
| Use after free | access after release | AddressSanitizer |
| Double free | released twice | AddressSanitizer |
| Overflow | beyond the end | AddressSanitizer |
| Uninitialised | value never set | MemorySanitizer, Valgrind |

`g++ -g -O1 -fsanitize=address,undefined test.cpp && ./a.out` (Linux)

## Interview questions
### What is RAII?
See above. Then name three examples: `lock_guard`, `unique_ptr`, `fstream`. And the reason: no way out of the function can be forgotten.

### Stack or heap?
Stack: automatic, very fast, limited (some MB), lifetime = block. Heap: any size and lifetime, slower, must be released.

### What does the rule of three, five, zero say?
Three: whoever needs a destructor, copy constructor or copy assignment usually needs all three. Five: plus the two for moving. Zero: best is a class whose members do everything themselves.

### What goes wrong if you forget the copy constructor?
The default copies the pointer. Two objects release the same memory: double free.

### What is copy-and-swap?
Assignment takes its parameter **by value** and exchanges the contents. Correct with self-assignment, and with an exception the old state remains.

### Why must a destructor not throw?
If an exception is already on its way, a second ends the program with `std::terminate`. Destructors are `noexcept` by default.

### In which order are objects destroyed?
Reverse order of creation. Members: reverse of the declaration in the class, **not** of the initialiser list.

### `delete` or `delete[]`?
`new[]` requires `delete[]`. Mixed is undefined behaviour. Better: `std::vector` or `make_unique<T[]>`.

### How do you find a memory leak in a service?
First confirm: memory grows with constant load and does not fall. Then LeakSanitizer in the tests, heap profiler (heaptrack, jemalloc, ETW on Windows) and compare two snapshots. Watch out: a cache without a limit is no leak in the technical sense, but the same problem.

### What is a dangling pointer or reference?
Points to something that no longer exists: a returned reference to a local variable, an iterator after `push_back`, a `string_view` to a temporary string.

### What levels of exception safety exist?
None, **basic** (no leak, valid state), **strong** (all or nothing), **noexcept** (never throws).

## Traps
- `if (p) delete p;`: the check is unnecessary, `delete nullptr` is allowed.
- Setting a pointer to null after `delete` and thinking all copies were safe.
- Running sanitizers only once and not in the pipeline.

## Lead angle
Demand a build with AddressSanitizer and UndefinedBehaviorSanitizer that runs the normal tests every night. It costs one line in the build and finds errors that no functional test shows.
