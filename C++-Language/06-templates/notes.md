---
title: Templates and concepts
priority: 2
jd: C / C++
---
## Keywords to say
pattern for code, created when used · deduction · specialisation, full and partial · definition in the header · variadic, fold expression · SFINAE, `enable_if`, today **concepts** · `if constexpr` · CRTP · two-phase lookup, `typename` · code size, compile time

## 30-second answer
A template is a pattern from which the compiler creates a separate function or class for **each type used**. So there is no cost at run time, but more compile time and larger code. The definition has to be in the **header**, since the compiler must see it when using it. For special cases there is **specialisation**, for any number of arguments **variadic templates**. Conditions on types are expressed with **concepts** since C++20: readable, and the error message names the requirement. Before that people used SFINAE with `enable_if`, which I can read but no longer write.

## Learn
### Function, class, concept
{{code: templates.cpp#basics}}

### Any number of arguments, decision when compiling
{{code: templates.cpp#variadic}}

### CRTP: polymorphism without a virtual call
{{code: templates.cpp#crtp}}

### The old way and the new way
{{code: templates.cpp#constraint}}

## Interview questions
### Why must templates be in the header?
The compiler creates code at the place of use and needs the body for it. Alternative: `template class Stack<int>;` in a `.cpp`, if the types are known.

### Template or function overloading?
Overloading: few types with **different** code. Template: the same code for many types. A normal function that fits exactly wins over the template.

### Full and partial specialisation?
Full: for exactly one type. Partial: for a group, for example all pointers. Partial only for classes, for functions one overloads.

### What is SFINAE?
"Substitution failure is not an error": if inserting the types makes an invalid signature, this version is silently removed from the choice. Basis of `enable_if`.

### What do concepts improve?
Conditions with names, understandable errors, overloading by properties: the more specific version wins.

### `if constexpr` or `if`?
`if constexpr` discards the other branch when compiling, so it need not be valid for this type.

### What does CRTP do, and what is it used for?
The base receives the derived class as a parameter and calls its functions directly. For common functions without a vtable. Since C++23 "deducing this" does the same more simply.

### What are non-type parameters?
Values as parameters: `std::array<int, 5>`. Size known when compiling, therefore on the stack.

### Why does one write `typename T::value_type`?
The compiler does not know at the first reading whether that is a type or a value. `typename` tells it.

### What are the disadvantages of templates?
Compile time, code size (several versions in the instruction cache), long error messages, implementation visible.

### What is template metaprogramming?
Calculating when compiling. Today mostly with `constexpr` functions, much more readable than recursive templates.

### Where do you meet templates in testing?
GoogleTest: `TYPED_TEST` runs the same test for several types. Matchers and mocks are templates too. And a template parameter is a way of inserting a replacement without a virtual call.

## Traps
- `vector<bool>` is a specialisation and does not return a real `bool&`.
- Two `>>` were an error before C++11.
- Everything generic, although there is only one type.

## Lead angle
Watch the **build time** as you would a performance metric. Heavy templates in a header that is included everywhere cost each developer minutes per day. Tools such as `-ftime-trace` (Clang) show where.
