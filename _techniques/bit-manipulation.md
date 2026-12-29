---
title: Bit manipulation
priority: 2
jd: Data structures and algorithms, OS / kernel internals
---
## Keywords to say
XOR cancels equal values · `x & (x - 1)` clears the lowest 1 · `x & -x` keeps the lowest 1 · mask, set, clear, toggle · two's complement · unsigned for shifts · register and flag fields · power of two · endianness

## 30-second answer
Bits are used for flags in registers, protocols and permissions, and for small sets that must be fast. I need four operations: **set** with OR, **clear** with AND NOT, **toggle** with XOR, **test** with AND. Two tricks solve most questions: `x & (x − 1)` removes the lowest 1, and XOR of equal values is 0, so pairs disappear. In C and C++ I use **unsigned** types, because shifting negative numbers and overflow are traps.

## Learn
### The operations
| Aim | Code |
|---|---|
| Is bit k set? | `(x >> k) & 1` |
| Set bit k | `x \| (1u << k)` |
| Clear bit k | `x & ~(1u << k)` |
| Toggle bit k | `x ^ (1u << k)` |
| Lowest n bits | `x & ((1u << n) - 1)` |
| Remove the lowest 1 | `x & (x - 1)` |
| Only the lowest 1 | `x & -x` |
| Power of two? | `x && !(x & (x - 1))` |

### Two's complement
−x is `~x + 1`. With 8 bits: 5 is `00000101`, −5 is `11111011`. The range is −128 to 127, and there is no +128, so the negative of the smallest value overflows.

{{language-notes}}

### 1. Single number (LC 136)
XOR of all values. Pairs cancel, the single one stays.

{{solution: single-number}}

### 2. Number of 1 bits (LC 191)
Remove the lowest 1 until nothing is left: as many steps as there are ones.

{{solution: count-bits}}

### 3. Read and write a field in a register
The usual task in firmware: change bits 4 to 7 and leave all others as they were. Read, clear, set, write.

{{solution: field}}

### 4. Reverse bits (LC 190)
Swap halves, then quarters, and so on: five steps for 32 bits.

{{solution: reverse-bits}}

### 5. Sum of two integers without + (LC 371)
XOR is the sum without carry. AND, shifted left, is the carry. Repeat until there is no carry.

{{solution: add}}

### Practise next
Counting bits (LC 338) · Power of two (LC 231) · Missing number (LC 268) · Single number II (LC 137) · Single number III (LC 260) · Bitwise AND of numbers range (LC 201)

## Interview questions
### How do you check for a power of two?
`x > 0 && (x & (x - 1)) == 0`. A power of two has exactly one 1. Zero must be excluded.

### What does shifting do, and where are the traps?
Left by k multiplies by 2ᵏ, right divides. Traps in C and C++: shifting by the width of the type or more is undefined, and a right shift of a negative number depends on the implementation in C and before C++20. So use unsigned.

### What is endianness, and how do you find it out?
The order of the bytes of a number in memory. Little-endian (x86, usually ARM) stores the lowest byte first, network protocols use big-endian. Check: store 1 in a 32-bit number and look at its first byte.

### How do you swap two values without a third variable?
`a ^= b; b ^= a; a ^= b;`. It is a riddle, not good code: it fails when both names mean the same memory, and it is not faster.

### Why use bit flags and not several booleans?
One value for up to 64 flags: small, can be compared, stored and sent at once, and changed atomically. Hardware demands it anyway. The price is readability, so give names to the masks.

### How do you find the two numbers that appear once, when all others appear twice?
XOR of all gives `a ^ b`. Any 1 in it is a bit where they differ. Split all numbers by that bit and XOR each group.

### How do you test bit code?
0, 1, all ones, only the highest bit, alternating bits (`0x55555555`, `0xAAAAAAAA`), and the neighbours of the field: they must **not** change.

## Traps
- `x & 1 == 0` in C: `==` is evaluated first. Use brackets.
- `1 << 31` with a signed `int`. Write `1u << 31`.
- Python integers have no fixed width: use `& 0xFFFFFFFF`.
- Writing a register without reading it first, and so clearing other flags.

## Lead angle
In driver and firmware testing, a register test is a classic: write alternating patterns to each writable bit, read them back, check that reserved bits stay, and that reading a status register does not clear it by surprise.
