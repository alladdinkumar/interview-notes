---
title: Tricky output and boundary tests
priority: 2
jd: C / C++, Test case design
---
## Keywords to say
integer promotion: small types become `int` · signed with unsigned: becomes unsigned · integer division cuts off · octal with a leading 0 · `sizeof` does not calculate · short circuit · precedence: `==` before `&` · first ask: is it defined at all? · boundaries: 0, 1, max − 1, max, max + 1

## 30-second answer
For "what does this print?" I go in a fixed order. First: is it **defined** at all? `i = i++ + ++i` has no answer, and exactly that is the answer. Second: which **types** meet? Small types become `int`, and `int` with `unsigned` becomes `unsigned`, so −1 is suddenly huge. Third: **precedence**. Fourth: when is what calculated, for example with `&&` and `sizeof`. As a tester I then add which boundary values would have found the error.

## Learn
### Quiz with answers
Cover the comments. Everything here is defined and checked by running it.

{{code: quiz.c#quiz}}

### No answer: undefined or unspecified
| Code | Why |
|---|---|
| `i = i++ + ++i;` | changed twice without order |
| `printf("%d %d", i++, i++);` | order open, and undefined |
| `INT_MAX + 1` | signed overflow |
| `f() + g()` with output in both | order of calls not fixed |
| `char *s = "abc"; s[0] = 'x';` | constant text |
| `int x; printf("%d", x);` | never set |
| `printf("%d", sizeof(int));` | wrong format, must be `%zu` |

### A real bug and its boundary tests
{{code: quiz.c#boundary}}

## Interview questions
### What is integer promotion?
In calculations `char` and `short` first become `int`. So `200 + 100` with `uint8_t` gives 300, and only on storing 44.

### Why is `-1 < 1u` false?
−1 is converted to `unsigned`: 4294967295. `-Wextra` warns about it. A classic with `strlen(s) - 1` too.

### `if (x = 5)`: what happens?
Assignment, always true. The compiler warns with `-Wall`.

### `i++` or `++i`: is there a difference?
As a statement alone: none. In an expression: old or new value.

### Is there something wrong with `for (unsigned i = n - 1; i >= 0; --i)`?
Endless loop, `unsigned` is always ≥ 0. Correct: `for (unsigned i = n; i-- > 0;)`.

### What does `printf` return?
The number of characters written. `printf("%d", printf("abc"))` prints `abc3`.

### What does `break` do in a `switch` inside a loop?
Leaves only the `switch`. For the loop you need a flag, `goto`, or a function of your own.

### Can `main` be called recursively?
In C yes, in C++ not permitted.

### How do you exchange two numbers without a third variable, and what goes wrong?
With `a = a + b` it can overflow, with XOR it becomes 0 for the same address. Then say that you would take a third variable.

### Which boundary values do you test for an `int` parameter?
0, 1, −1, `INT_MAX`, `INT_MIN`, and the values around each limit in the specification. For lengths also 0, 1, exactly full, one more.

### How do you find overflow in tests?
`-fsanitize=undefined` (signed), `-ftrapv`, `__builtin_add_overflow` in the code, and boundary values. Unsigned overflow is allowed, so UBSan is silent there: compare results with a calculation in 64 bits.

### Why should you compare `float` with a tolerance?
0.1 has no exact binary form. And `0.1f == 0.1` compares `float` with `double`: false.

## Traps
- Explaining an undefined expression with "from right to left".
- Trying it with one compiler and calling it the rule.
- `#define` without parentheses in such tasks.

## Lead angle
If you are asked such puzzles for a lead role, answer and then turn it: "I would not accept this line in review, and `-Wall -Wextra -Werror` would stop it before that." This shows judgement in place of memorising.
