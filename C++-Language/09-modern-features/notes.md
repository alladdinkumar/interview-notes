---
title: Modern C++: 11 to 26
priority: 2
jd: C / C++
---
## Keywords to say
C++11: `auto`, lambda, move, smart pointers, threads · 14: `make_unique` · 17: `optional`, `variant`, `string_view`, structured bindings, `if constexpr`, filesystem · 20: concepts, ranges, coroutines, modules, `<=>`, `span`, `format`, `jthread` · 23: `expected`, `print`, deducing this, `flat_map` · 26: reflection, contracts, `std::execution` · capture by value or reference

## 30-second answer
**C++11** was the great change: smart pointers, moving, lambdas, threads. **C++17** brought practical types: `optional` for "perhaps", `variant` for "one of these", `string_view` for reading. **C++20** has the four large ones: concepts, ranges, coroutines, modules, and small ones that I use daily, such as `span`, `format` and `jthread`. **C++23** adds `expected` for errors as return values, and `print`. In an interview I name for each feature the **problem** it solves, and I ask which standard the project uses, because many are at 17.

## Learn
### Values instead of special cases: optional, variant
{{code: modern.cpp#types}}

### Lambdas and their captures
{{code: modern.cpp#lambda}}

### Small things for every day
{{code: modern.cpp#small}}

### `expected` (C++23, not run here)
```cpp
std::expected<int, std::string> parse(std::string_view s) {
    int value{};
    auto [end, error] = std::from_chars(s.data(), s.data() + s.size(), value);
    if (error != std::errc{}) return std::unexpected("not a number");
    return value;
}
auto port = parse(text).transform([](int p) { return p + 1; }).value_or(8080);
```

## Interview questions
### Which features of C++11 matter most?
`auto`, range-for, lambdas, move semantics, `unique_ptr` and `shared_ptr`, `nullptr`, `override`, `enum class`, `constexpr`, threads.

### What captures does a lambda have?
`[x]` copy, `[&x]` reference, `[=]` all by copy, `[&]` all by reference, `[this]` the object, `[p = std::move(p)]` with initialisation. Copied values are constant without `mutable`.

### When is `[&]` dangerous?
If the lambda lives longer than the variables: passed to a thread, stored as a callback. Then list and copy each one.

### What is a lambda technically?
An object of its own class with `operator()`. Without a capture it can be converted into a function pointer.

### `std::function` or template parameter?
`std::function` stores any callable thing, costs an indirect call and maybe memory. A template can be inlined. It cannot hold a lambda that contains a `unique_ptr`, since it demands copying. For that C++23 has `std::move_only_function`.

### `optional`, exception, or `expected`?
`optional`: absence is normal and needs no reason. `expected`: error with a reason that the caller usually handles. Exception: rare, handled further up.

### `variant` or inheritance?
Variant: the types are fixed, functions are often added, no heap. Inheritance: new types are often added.

### What does the spaceship operator do?
`<=>` gives less, equal or greater in one step. With `= default` the compiler creates all six comparisons.

### What are modules supposed to improve?
Faster compilation and no macros that leak out. Support in build tools is still uneven, so clarify first.

### `enum` or `enum class`?
`enum class`: names within its own scope, no silent conversion to `int`.

### What is new in C++26?
Reflection when compiling, contracts (`pre`, `post`, `contract_assert`), and `std::execution` for asynchronous work. For testers contracts are the most exciting: conditions stand in the signature and can be checked.

### How do you introduce a new standard in an old project?
First only switch the compiler and get the tests green, then new code in the new style, old code when it is touched. With `clang-tidy` (`modernize-*`) for mechanical changes.

## Traps
- Listing features without use.
- `string_view` as a member: the text may be gone.
- Structured bindings copy without `&`.

## Lead angle
`std::variant`, `optional` and `expected` move errors from run time to compile time. Say as a tester: "I like types that make a whole class of test cases unnecessary."
