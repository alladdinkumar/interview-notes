---
title: Matrix and number problems
priority: 2
jd: Data structures and algorithms
---
## Keywords to say
row and column limits · transpose + reverse = rotate · layer by layer · first row and column as marks · greatest common divisor by Euclid · fast power by squaring · sieve of Eratosthenes · overflow · modulo

## 30-second answer
Matrix questions test careful index work: I name the limits, `top, bottom, left, right`, and test with a non-square matrix. Useful facts: rotating by 90° is **transpose, then reverse each row**. For numbers, three tools are enough: **Euclid** for the greatest common divisor, **squaring** for powers in O(log n), and the **sieve** for all primes up to n. Always mention overflow, zero and negative input.

## Learn
### Which tool?
| The question says | Tool |
|---|---|
| spiral, layer | four limits that move inwards |
| rotate in place | transpose + reverse |
| set whole rows and columns | marks in the first row and column |
| smallest common multiple, fractions | `a / gcd(a, b) * b` |
| xⁿ, large n, modulo | power by squaring |
| all primes up to n | sieve, O(n log log n) |

{{language-notes}}

### 1. Spiral matrix (LC 54)
After each side move its limit inwards. Before the last two sides check that something is left.

{{solution: spiral}}

### 2. Rotate image (LC 48)
Clockwise: transpose, then reverse each row. Counter-clockwise: transpose, then reverse the order of the rows.

{{solution: rotate}}

### 3. Set matrix zeroes (LC 73)
Use the first row and column as marks. Remember separately whether the first column itself had a zero.

{{solution: zeroes}}

### 4. Pow(x, n) (LC 50)
n = 13 = 8 + 4 + 1, so x¹³ = x⁸ · x⁴ · x¹. Square x in each step and multiply where the bit is 1.

{{solution: power}}

### 5. Count primes (LC 204) and the greatest common divisor
Cross out multiples, starting at p². Euclid: `gcd(a, b) = gcd(b, a mod b)`.

{{solution: primes}}

### Practise next
Search a 2D matrix II (LC 240) · Game of life (LC 289) · Plus one (LC 66) · Happy number (LC 202) · Reverse integer (LC 7) · Sqrt(x) (LC 69) · FizzBuzz (LC 412)

## Interview questions
### Why does Euclid's method work, and how fast is it?
Each common divisor of a and b also divides `a mod b`, so the set of common divisors stays the same. After two steps the larger number is at least halved, so O(log n).

### How do you check whether a number is prime?
Divide by 2, 3, 5 … up to the square root: O(√n). A larger factor always has a smaller partner. For all primes up to n, use the sieve.

### Why start crossing out at p²?
Smaller multiples of p have a smaller prime factor and are crossed out already.

### How do you avoid overflow in modular multiplication?
Take the remainder after **each** multiplication, and use 64 bits for the product of two 32-bit numbers.

### Row by row or column by column: does the order matter?
For the result no, for the time yes. C and C++ store rows one after the other. Walking along the rows uses each cache line fully. Column by column on a large matrix can be several times slower.

### How do you test matrix functions?
1×1, one row, one column, 2×3 and 3×2, square, empty. Properties: four rotations give the original, and the spiral contains every element once.

## Traps
- Spiral: a single remaining row or column is printed twice.
- Rotating a matrix that is not square "in place".
- `pow` with negative n: in C, `-n` overflows for the smallest `int`.
- Treating 1 as a prime.

## Lead angle
The row or column question is the best door from an easy exercise to performance. If you mention it unasked and name the cache line, the interviewer sees that you think about how code really runs.
