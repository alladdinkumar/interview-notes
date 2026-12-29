---
title: Virtual functions and polymorphism
priority: 1
jd: C / C++, OOP and design patterns
---
## Keywords to say
vtable per class, vptr per object · decided at run time · `override`, `final` · virtual destructor · pure virtual = abstract · slicing · no virtual call in the constructor · static polymorphism: template, CRTP · diamond, virtual inheritance · `dynamic_cast`

## 30-second answer
With `virtual` the **run-time type** of the object decides which function is called. Technically each class with virtual functions has a table of function addresses, the **vtable**, and each object a pointer to it. A call is thus one more step and can hardly be inlined, usually a few nanoseconds. A base class must have a **virtual destructor** if objects are deleted through it. I write **`override`** on every overriding function, because the compiler then finds a wrong signature. If the type is known when compiling, templates do the same without cost.

## Learn
### Basics in code
{{code: virtual.cpp#shapes}}

{{code: virtual.cpp#traps}}

### What it looks like in memory
{{diagram: vtable}}

### A vtable built by hand
Shows that there is nothing magic about it:

{{code: vtable.cpp#manual}}

## Interview questions
### How do virtual functions work inside?
See above: vptr at the beginning of the object, vtable per class, index per function. Three steps: read vptr, read address, jump. An object becomes 8 bytes larger.

### Why a virtual destructor?
`Base* p = new Derived; delete p;` without `virtual` is undefined behaviour, usually only the base part is cleared up. Rule: public and virtual, or protected and not virtual.

### What is slicing?
`Base b = derived;` copies only the base part. Happens unnoticed with passing by value and with `vector<Base>`. Remedy: reference or `unique_ptr<Base>`.

### Can a constructor be virtual?
No, the type must be known when creating. A virtual `clone()` is the usual replacement.

### What happens on a virtual call in the constructor?
The version of the class currently being built runs, not that of the derived one, because that part does not exist yet. With a pure virtual function: crash.

### Overloading, overriding, hiding?
Overloading: same name, other parameters. Overriding: virtual, same signature. Hiding: a function in the derived class with the same name hides **all** of the base, `using Base::f;` brings them back.

### What is an abstract class, what an interface?
Abstract: at least one pure virtual function (`= 0`). C++ has no keyword for interface. One uses a class with only pure virtual functions and a virtual destructor.

### What is the diamond problem?
B and C inherit from A, D from both: A exists twice. `virtual` inheritance makes it one. Better: avoid it with composition.

### What does `override` bring, what `final`?
`override`: compiler checks that something is really overridden. `final`: nobody may override further, and the compiler can call directly (devirtualisation).

### Dynamic or static polymorphism?
Dynamic: different types in one list, plug-ins, smaller code. Static (templates, concepts, CRTP): type known when compiling, can be inlined, longer compile times.

### When do you use `dynamic_cast`?
Rarely: for safe conversion downwards. Returns `nullptr` or throws with references. Often shows that a virtual function is missing.

### How expensive is a virtual call really?
1 to 3 ns if the target is in the cache and well predicted. The real cost is the missing inlining. Measure before you change a design for it.

## Traps
- Default arguments in virtual functions: these follow the **static** type.
- `vector<Shape>` instead of `vector<unique_ptr<Shape>>`.
- Forgotten `const`: becomes a new function instead of an override.

## Lead angle
Interfaces with virtual functions are the seams at which GoogleMock replaces parts. So "is this testable?" in C++ often means "is there an interface here?". For hot paths a template parameter serves the same purpose.
