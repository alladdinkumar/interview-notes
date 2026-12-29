---
title: Move semantics
priority: 2
jd: C / C++
---
## Keywords to say
lvalue has a name, rvalue is temporary · `&&` · `std::move` is only a cast · take over instead of copying · moved-from: valid but unspecified · `noexcept`, otherwise `vector` copies · RVO: do not `return std::move(x)` · perfect forwarding, `std::forward`, forwarding reference

## 30-second answer
Moving means: **take over** the contents of an object that nobody needs any longer, instead of copying them. A vector with a million elements then only changes three pointers. **`std::move` moves nothing**: it is a cast that says "you may plunder this". The work is done by the move constructor. The old object remains **valid but with unspecified content**. The move constructor should be **`noexcept`**, otherwise `std::vector` prefers to copy when growing. On `return` of a local variable I write no `std::move`, since the compiler already avoids the copy.

## Learn
### Count copies and moves
{{code: move.cpp#counter}}

{{code: move.cpp#cases}}

### Passing on without loss
In a template `T&&` accepts everything. `std::forward` passes on exactly what came in.

{{code: move.cpp#forward}}

## Interview questions
### What is an lvalue, what is an rvalue?
Lvalue: has a name and an address, `x`. Rvalue: temporary or released with `std::move`, for example `x + 1` or `make()`. Only rvalues bind to `T&&`.

### What does `std::move` do?
A cast to `T&&`, nothing more. If the class has no move constructor, copying happens silently. Also with a `const` object, since it cannot be plundered.

### `std::move` or `std::forward`?
`move`: always to an rvalue. `forward`: only if an rvalue was passed in, used in templates with `T&&`.

### What state is an object in after moving?
Valid but unspecified: assign a new value or destroy, do not read. For `unique_ptr` it is defined: empty.

### Why must moving be `noexcept`?
When a vector grows, it moves its elements. If one threw in the middle, the old state would be destroyed. So without `noexcept` it copies, for safety, and that costs performance unnoticed.

### Why not `return std::move(local);`?
It prevents the return value optimisation (NRVO). Without it the object is often built directly at its destination, not even moved. If that is not possible, moving is automatic.

### What is guaranteed copy elision?
Since C++17 `T x = make();` with a temporary neither copies nor moves, even for types that can do neither.

### By value and move, or `const&`?
If the function **keeps** the value: by value, then `std::move` into the member. One copy or one move, as the caller wishes. If it only reads: `const&`.

### When does the compiler create the move operations itself?
If the class declares neither destructor nor copy operations. Whoever writes only a destructor silently loses moving. Hence rule of zero or five.

### How much does moving bring?
Much with large data on the heap. Nothing with an `int` or an array inside the object (`std::array`), as there is nothing to take over. Short strings (SSO) are copied too.

### What is a forwarding reference?
`T&&` with **deduced** `T`. Combined with an lvalue it becomes `T&` (reference collapsing). `std::string&&` on the other hand is always an rvalue reference.

## Traps
- Using an object after `std::move`.
- `const std::string s; f(std::move(s));` copies.
- `std::forward` twice on the same argument.

## Lead angle
A missing `noexcept` is a good example of a performance regression that no functional test finds. A micro-benchmark that counts **allocations** finds it, and reliably so, since the number does not vary.
