---
title: Undefined behaviour and tricky questions
priority: 2
jd: C / C++
---
## Keywords to say
undefined: anything may happen · unspecified: one of several · implementation-defined: documented · signed overflow, null, out of bounds, use after free, data race, uninitialised · the optimiser **assumes** it does not occur · UBSan, ASan, TSan · `bit_cast`, `memcpy` · static initialisation order

## 30-second answer
With **undefined behaviour** the standard says nothing about what happens: crash, wrong value, or apparently correct. The danger lies in the optimiser, which **assumes** it never occurs and removes checks. So a program works in debug and fails in release. Typical: signed overflow, access out of bounds, use after release, uninitialised variables, data races. To be distinguished: **unspecified** (one of several permitted results, for example order of arguments) and **implementation-defined** (documented, for example the size of `int`). My tools are the **sanitizers** in the pipeline and warnings treated as errors.

## Learn
### Wrong and right
| Wrong | Why | Right |
|---|---|---|
| `if (a + b < a)` for overflow | the compiler removes the check | compare **before** adding |
| `v[v.size()]` | out of bounds | `v.at(i)`, or check |
| `*(float*)&i` | strict aliasing | `std::bit_cast<float>(i)` |
| `1 << 32` for a 32-bit `int` | shifted by the full width or more | check the width, or `1ull << 32` |
| `1 << 31` in C, and in C++ before 20 | does not fit into `int`. C++20 defines it as the smallest `int` | `1u << 31` works everywhere |
| `i = i++ + 1` before C++17 | no order | two lines |
| `return local_variable;` as a reference | dangling | return by value |
| missing `return` in a function with a result | anything | `-Wreturn-type` as an error |

{{code: safe.cpp#safe}}

### Quiz: what is printed?
Every answer here is defined and checked. Think first.

{{code: safe.cpp#quiz}}

## Interview questions
### What does undefined behaviour mean?
See above. Name the consequence too: even **earlier** parts of the program may behave strangely, since the compiler draws conclusions from it.

### Why does the language have it at all?
Speed and portability: no check at each access, and freedom for the optimiser.

### Undefined, unspecified, implementation-defined: one example each?
Signed overflow. Order in which arguments of a function are calculated. Whether `char` is signed.

### Works in debug, crashes in release. How do you proceed?
Suspect undefined behaviour: uninitialised variable, race, out of bounds. Build with `-O2 -g` and ASan plus UBSan, separately TSan. Read warnings with `-Wall -Wextra`. Only then think of a compiler bug.

### Is overflow of `unsigned` undefined?
No, it wraps around modulo 2ⁿ. Only signed overflow is undefined.

### What is strict aliasing?
The compiler may assume that pointers of different types do not point to the same object. Exception: `char`, `unsigned char`, `std::byte`.

### What is the static initialisation order fiasco?
Global objects in different files: order not fixed. If one uses the other, it may be empty. Solution: function with a local `static`.

### `delete` twice, `delete nullptr`?
Twice: undefined. `nullptr`: explicitly allowed.

### Is `sizeof` of an empty class zero?
No, 1, so that each object has its own address. As a base class it may take no room (empty base optimisation).

### What do `++i` and `i++` return?
`++i`: the variable itself after increasing. `i++`: a copy of the old value. For iterators prefer `++i`.

### How do you find a memory corruption?
The crash is often far away from the cause. First AddressSanitizer: it stops at the **first** wrong access and names the place of allocation and release. If that cannot be built: Valgrind, a debug heap (Page Heap on Windows), a hardware watchpoint on the destroyed address. Make the case small and repeatable, then `git bisect`.

### Which sanitizer finds what?
ASan: memory. UBSan: overflow, null, shifts. TSan: races. MSan: uninitialised (only Clang). ASan and TSan not in the same build. Slowdown: 2 times with ASan, 5 to 15 with TSan.

### How do you prevent it in a team?
Warnings as errors, sanitizers in the pipeline, clang-tidy, containers in place of arrays, hardened standard library (`_GLIBCXX_ASSERTIONS`), fuzzing for parsers.

## Traps
- "It works on my machine" as proof.
- Trying an example with undefined behaviour in the interview and explaining the result as a rule.
- Comparing signed with unsigned: −1 becomes a huge number.

## Lead angle
Offer a clear plan: one additional pipeline per night with ASan and UBSan over the existing tests. Effort one day, and in most old code bases it finds real errors in the first week.
