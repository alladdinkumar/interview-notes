---
title: Preprocessor and build
priority: 2
jd: C / C++, CI/CD
---
## Keywords to say
preprocess → compile → assemble → link · macro is text · parentheses around everything · side effect twice · `do { } while (0)` · include guard · `#` text, `##` join · X macro · static library `.a`, shared `.so` · undefined reference, multiple definition · `-Wall -Wextra -Werror` · make: only what changed

## 30-second answer
Building takes four steps: the **preprocessor** inserts headers and replaces macros, the **compiler** produces assembly, the **assembler** an object file, the **linker** connects everything with the libraries. A macro is pure **text replacement** without types. Hence parentheses around each parameter and the whole, and no argument with a side effect, as it could be calculated twice. Where possible I take `static inline` functions, `enum` or `const`. Macros remain useful for conditional compilation, for `__FILE__` and `__LINE__` in test frameworks, and for X macros.

## Learn
### Traps and how to avoid them
{{code: macros.c#traps}}

### Useful macros
{{code: macros.c#useful}}

### See the steps
```bash
gcc -E main.c          # only the preprocessor: what did my macro become?
gcc -S -O2 main.c      # assembly
gcc -c main.c          # object file
nm main.o              # which names are defined (T) or missing (U)?
gcc main.o util.o -o app -lm
ldd app                # which shared libraries does it need? (Linux)
```

## Interview questions
### What happens from source code to program?
The four steps, with one typical error each: header missing, wrong type, (assembler rarely), *undefined reference*.

### Macro or function?
Macro: no types, no address, argument perhaps calculated several times, hard to debug. `static inline`: the same speed with checks.

### `typedef` or `#define` for a type?
`typedef`. The compiler knows it as a type, with scope and clear error messages, while `#define` only replaces text. The classic example: with `#define PTR int *`, the line `PTR a, b;` makes only `a` a pointer. With `typedef int *Ptr;`, `Ptr a, b;` makes two.

### Why `do { … } while (0)`?
So that several statements act as **one**, also in `if (x) MACRO(); else …` without braces.

### What is an include guard?
Prevents a header from being inserted twice: `#ifndef NAME_H … #endif` or `#pragma once`.

### `#include <x>` or `"x"`?
Angle brackets: system paths. Quotes: first the directory of the file, then the system paths.

### Static or shared library?
Static: copied into the program, larger, independent. Shared: loaded at the start, shared by several programs, one update for all, but dependent on the version.

### What does "undefined reference" mean?
The compiler knew the declaration, but the linker finds no definition: file or library missing, or in the wrong order (`-l` after the object files).

### What does `-O2` change, and why does it find errors?
Inlining, reordering, removing unnecessary things. Undefined behaviour becomes visible, unprotected loops run forever.

### What does `make` do?
Compares times of files and rebuilds only what is older than its sources. Typical fault: missing dependency on a header, then old code remains. Remedy: `-MMD`.

### What does `#ifdef DEBUG` do to tests?
You test another program than the one shipped. Keep such differences small, and test the release build too.

### Why does `assert` not suffice for checking input?
With `-DNDEBUG` it disappears completely, including side effects inside it. For programming errors yes, for input from outside no.

### What is a reproducible build?
The same source gives the same bytes. Needs fixed versions, no times in the output. Important for tracing and for supply chain security.

## Traps
- `#define MAX 10;` with a semicolon.
- A space between macro name and parenthesis.
- Suppressing warnings instead of clarifying them.

## Lead angle
Propose for old C projects: warnings as errors only for **new and changed** files. That way the number falls without stopping the team. This is a typical decision of a lead and a good story.
