---
title: Bit operations
priority: 1
jd: C / C++, Computer architecture / hardware, Data structures and algorithms
---
## Keywords to say
set `|=`, clear `&= ~`, toggle `^=`, test `&` · mask and shift · read, modify, write · `x & (x - 1)` removes the lowest bit · `x & -x` isolates it · power of two · always `unsigned` · shift by the full width is undefined · XOR removes pairs

## 30-second answer
Four basic operations: **set** with OR, **clear** with AND and an inverted mask, **toggle** with XOR, **test** with AND. For a register field: clear first, then insert the new value shifted, and leave the other bits alone. Two tricks solve most tasks: `x & (x - 1)` deletes the lowest set bit, for counting bits and testing for a **power of two**, and XOR of all numbers leaves the one without a partner. I always use **unsigned** types, because shifting negative numbers or by the full width is undefined.

## Learn
### Basics and register fields
{{code: bits.c#basics}}

### The tricks
{{code: bits.c#tricks}}

### Recognise the task
| Task | Idea |
|---|---|
| Number of set bits | `x &= x - 1` until 0, or popcount |
| Differing bits of two numbers | count bits of `a ^ b` |
| One number without a partner | XOR of all |
| Missing number 0..n | XOR with the indexes |
| All subsets | count from 0 to 2ⁿ − 1 |
| Round up to alignment | `(x + a - 1) & ~(a - 1)` |

## Interview questions
### How do you set, clear, toggle and test bit n?
`x |= 1u << n;` `x &= ~(1u << n);` `x ^= 1u << n;` `(x >> n) & 1u`.

### How do you change a field in a register?
Read, clear the field with a mask, insert the new value, write once. Danger: between reading and writing an interrupt can change it. So protect it, or use the set and clear registers of the hardware.

### How do you test for a power of two?
`x && !(x & (x - 1))`. Do not forget 0.

### How many bits are set?
Loop with `x &= x - 1`: as many rounds as set bits. Built in: `__builtin_popcount`, in C23 `stdc_count_ones`.

### Exchange two variables without a third one?
With XOR. Then add: not used in practice, since it is not faster, and if both are the same address, the value becomes 0.

### What does `>>` do with negative numbers?
Implementation-defined, mostly the sign is filled in. `<<` with negative numbers is undefined.

### Why is `1 << 31` wrong?
`1` is a signed `int`, and the result does not fit, so in C it is undefined. Write `1u << 31`, for 64 bits `1ull << n`. (C++20 has defined it, C has not.)

### How do you reverse the bits of a number?
Exchange halves: 16, 8, 4, 2, 1. Five steps in place of 32.

### What does `~0u` give?
All bits set. `~0u >> (32 - n)` is a mask with n bits, for n from 1 to 32.

### How are negative numbers stored?
Two's complement: invert and add 1. So there is one zero, and addition works without a special case. Range −2³¹ to 2³¹ − 1, and so `-INT_MIN` does not fit.

### Difference between `&` and `&&`?
Bitwise or logical. `&&` stops when the left side is false. `2 & 1` is 0, `2 && 1` is 1.

## Traps
- `x & 1 == 0` means `x & (1 == 0)`. Use parentheses.
- `~` on `uint8_t` gives an `int` with all upper bits set.
- `if (flags & A | B)`.

## Lead angle
For hardware and firmware tests: walking ones and walking zeros (1, 2, 4, 8 …) find short circuits and swapped lines. 0x55 and 0xAA find neighbours that influence each other. This is the bit question from the tester's view.
