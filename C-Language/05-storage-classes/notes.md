---
title: static, extern, const, volatile
priority: 1
jd: C / C++, OS / kernel internals
---
## Keywords to say
scope, lifetime, linkage · `auto`, `register`, `static`, `extern` · `static` in a function: keeps its value · `static` at file level: visible only here · `extern`: declaration, memory elsewhere · `const`: read-only, not constant · `volatile`: read each time, **no** protection between threads · `const volatile` status register

## 30-second answer
A storage class determines **where** a name is visible, **how long** the variable lives and **who** can reach it. `static` has two meanings: within a function the variable keeps its value between calls, at file level the name is hidden from other files. `extern` says "defined elsewhere". **`volatile`** is the favourite question: the compiler must really do each access, as the value may change from outside, for hardware registers, signal handlers or memory shared with an interrupt. It makes nothing **atomic** and gives no order between threads. For that I need atomics or a lock.

## Learn
### Overview
| Class | Scope | Lifetime | Start value |
|---|---|---|---|
| local (`auto`) | block | block | undefined |
| `static` in a function | block | program | 0 |
| `static` at file level | file | program | 0 |
| global | all files, with `extern` | program | 0 |
| `register` | block | block | undefined, no address |

### In code
{{code: storage.c#static}}

{{code: storage.c#volatile}}

## Interview questions
### What does `static` mean?
Both meanings, see above. Consequence: a function with static state is not **reentrant**.

### What is the difference between declaration and definition?
Declaration: name and type, any number of times. Definition: reserves memory or contains the body, exactly once.

### What happens with a global variable defined in a header?
Each `.c` file gets its own, the linker reports *multiple definition*. Correct: `extern` in the header, definition in one `.c` file.

### What does `volatile` do, and where do you need it?
See above. Three places: memory-mapped registers, variable between interrupt or signal handler and main program, `setjmp`.

### Why is `volatile` not enough between threads?
`count++` remains three steps, and the CPU can reorder accesses. It lacks atomicity and memory barriers. The Linux kernel documentation expressly advises against it: use locks, `READ_ONCE`, atomics.

### Can a variable be `const` and `volatile`?
Yes: a status register. The program must not write it, the hardware changes it.

### Is `const` in C a constant?
Not really. `const int n = 5;` is a read-only variable and no constant expression, for example not permitted as a `case`. For this `enum` or `#define`.

### Can you change a `const` through a pointer?
If the object itself was defined as `const`: undefined. If only the pointer is: allowed after a cast, but bad style.

### What does `register` still do today?
Practically only: the address must not be taken. The compiler decides better itself.

### What is `sig_atomic_t`?
A type that can be written in one step with respect to a signal handler. `volatile sig_atomic_t stop;` is the correct pattern.

### Global variables: why avoid them?
Hidden dependencies, tests influence each other, trouble with threads. Better a struct with the state that is passed.

## Traps
- Assuming that a local variable starts with 0.
- A `static` buffer as the return value: the next call overwrites it.
- "volatile makes it thread-safe".

## Lead angle
In embedded interviews this is the first filter. Give an example with consequence: "Without `volatile` the loop `while (!ready)` works in debug, and with `-O2` it becomes an endless loop." This shows you know why bugs appear only in the release build.
