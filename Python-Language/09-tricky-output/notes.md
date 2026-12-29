---
title: What does this print?
priority: 2
jd: Python
---
## Keywords to say
default evaluated once · late binding · same object · in place or new · identity of small numbers · chained comparison · `finally` wins · generator used once · name mangling · bankers' rounding

## 30-second answer
These questions check whether I know the **rules**, not whether I can guess. I read the code aloud and name the rule: "The default list is created once, so the second call sees the first value." If I am not sure, I say which two results are possible and what decides between them. That is better than a fast wrong answer.

## Learn
Cover the answers and say the rule before you look. All outputs were checked by running the code.

### The rules behind almost all of them
1. Assignment binds a name and copies nothing.
2. `def` evaluates defaults once.
3. A closure looks a variable up when it is **called**.
4. `+=` changes a list in place, but makes a new tuple, string or number.
5. A name that is assigned in a function is local everywhere in it.
6. Class attributes are shared until an instance assigns its own.

## Interview questions
### 1. Default list
{{code: quiz.py#default}}

`[1]`, then `[1, 2]`. The default list is created once and shared by all calls.

### 2. Lambdas in a loop
{{code: quiz.py#lambdas}}

`[2, 2, 2]`. All three look up `i` when they are called, and then it is 2. Fix: `lambda i=i: i`.

### 3. Three rows
{{code: quiz.py#rows}}

`[[1, 0], [1, 0], [1, 0]]`. The outer list contains the same row three times.

### 4. Plus or plus-equals
{{code: quiz.py#plus}}

`[1, 2, 3] [1, 2, 3]`, then `[1, 2, 3] [1, 2, 3, 4]`. `+=` changes the shared list, `b + [4]` makes a new one.

### 5. A list in a tuple
{{code: quiz.py#tuple_list}}

`TypeError ([1, 2],)`. The list **is** extended, and then the assignment into the tuple fails. Both happen.

### 6. Class attribute
{{code: quiz.py#class_attribute}}

`5 1 1`, then `[7] [7]`. `a.n = 5` creates an attribute on the instance. `a.items.append` changes the shared list.

### 7. finally
{{code: quiz.py#finally_wins}}

`finally`. The return in `finally` replaces the first one.

### 8. Chained comparison
{{code: quiz.py#chain}}

`False True`. Comparisons are **chained**. `1 < 2 == True` means `1 < 2 and 2 == True`, which is `False`. And
`False == False in [False]` means `False == False and False in [False]`, which is `True`.

### 9. Rounding
{{code: quiz.py#rounding}}

`0 2 2`, then `2.67`. Python rounds halves to the **even** neighbour. And 2.675 is stored slightly below 2.675.

### 10. Local or global
{{code: quiz.py#local}}

`UnboundLocalError`. The assignment further down makes `x` local in the entire function.

### 11. Generator used twice
{{code: quiz.py#generator}}

`6 0`. The generator is empty after the first sum.

### 12. Removing in a loop
{{code: quiz.py#removing}}

`[1, 2, 3, 4]`, although `[2, 4]` was the aim. After each removal the list moves up by one, and the loop skips the next
element. Build a new list: `[n for n in numbers if n % 2 == 0]`.

### 13. Keys that are equal
{{code: quiz.py#keys}}

`{1: 'c'}`. `1 == 1.0 == True` and their hashes are equal, so it is one key. The first key stays, the last value wins.

### 14. Strings and multiplication
{{code: quiz.py#strings}}

`33 [1, 2, 1, 2] -4 -1`. `//` rounds **down**, not towards zero. `%` gets the sign of the divisor: `-7 % 2` is 1, `7 % -2` is -1.

### 15. or and and
{{code: quiz.py#or_and}}

`qa 0 []`. `or` and `and` return one of their **operands**, not a bool.

### 16. Except and its name
{{code: quiz.py#except_name}}

`NameError`. The name after `as` is deleted at the end of the `except` block.

### 17. is with numbers
`a = 256; b = 256; a is b` is `True` in CPython, because −5 to 256 are cached. For 257 it depends on whether both were compiled together. The right answer is: "never compare numbers with `is`".

## Traps
- Giving the output without the rule.
- Arguing whether anyone would write such code. Say: "I would flag it in a review, and this is why."

## Lead angle
As an interviewer I use only one such question, and take it from a real defect: the shared default list that made tests depend on their order. It shows quickly who has debugged Python and who has only read about it.
