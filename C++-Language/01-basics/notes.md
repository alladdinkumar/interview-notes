---
title: C++ basics that are always asked
priority: 1
jd: C / C++, OOP and design patterns
---
## Keywords to say
reference: alias, never null · pointer: can be null, can change · pass by value, `const&`, `&&` · `const` at the right place · `constexpr` · overloading · `struct` = public `class` · static member · initialisation with `{}` · `explicit` · compile, link, one definition rule · `auto`

## 30-second answer
C++ gives control over memory and speed, with abstractions that cost nothing if I do not use them. The questions at the beginning are nearly always the same: **reference or pointer**, how to **pass parameters**, what **`const`** means, and how a program is **built**. My rules: small types by value, large ones as `const&`, pointer only if "nothing" is a valid value, `const` everywhere it is possible, initialise with braces, constructors with one argument `explicit`.

## Learn
### Reference, pointer, value
{{code: basics.cpp#passing}}

### const and constexpr
{{code: basics.cpp#const}}

### Initialisation and explicit
{{code: basics.cpp#init}}

### From source to program
| Step | Does | Typical error |
|---|---|---|
| Preprocessor | inserts `#include`, replaces macros | file not found |
| Compiler | each `.cpp` alone → object file | syntax, types |
| Linker | connects everything | *undefined reference*, *multiple definition* |

## Interview questions
### What is the difference between a pointer and a reference?
A reference is another name for an existing object: must be initialised, never null, cannot be changed to another one. A pointer is a variable with an address: may be null, may point elsewhere, allows arithmetic.

### How do you pass parameters?
Only read: small types by value, large as `const T&`. Change: `T&`. Take over: by value and then `std::move`. Read text: `std::string_view`. Optional: pointer or `std::optional`.

### Read this: `const int* p`, `int* const p`, `const int* const p`.
From right to left. Pointer to constant int. Constant pointer to int. Both constant.

### What does `const` behind a method mean?
The method does not change the object and may be called on constant objects. `mutable` members (mutex, cache) are excepted.

### `const` or `constexpr`?
`const`: does not change after initialisation, value possibly only known at run time. `constexpr`: can be calculated at compile time. `consteval`: must be.

### `struct` or `class`?
Only the default differs: public or private, for inheritance as well. Custom: `struct` for simple data.

### What does `static` mean?
In a function: one variable for all calls. In a class: belongs to the class and not to an object. At file level: visible only in this file.

### What does `explicit` do?
Prevents silent conversion. Without it, `void wait(Seconds)` could be called with `wait(5)`, and nobody notices that milliseconds were meant.

### What is the one definition rule?
Each function and variable has exactly one definition in the program. In headers therefore only declarations, `inline`, or templates.

### Why braces for initialisation?
They forbid loss: `int x{3.7}` does not compile. Exception to know: `vector<int>{5, 1}` has two elements, `vector<int>(5, 1)` has five.

### `new`/`delete` or `malloc`/`free`?
`new` calls the constructor and throws on failure. `malloc` only gives raw memory. Never mix them. In modern code neither appears: containers and smart pointers.

### What does `auto` do, and when is it harmful?
The compiler determines the type. It removes `const` and reference: `auto x = list[0]` **copies**. So `const auto&` for reading.

### `inline`: what does it mean today?
Mainly: may be defined in several files. Whether code is really inserted is decided by the compiler.

### What is a namespace for?
Avoid name clashes. Never `using namespace std;` in a header.

## Traps
- Reference to a local variable returned.
- `=` compared with `==` in a condition.
- `for (auto x : large)` copies every element.

## Lead angle
As a test lead you do not have to be the best C++ developer. But you should be able to **read** a crash report and an error of the linker. Show this with a real case.
