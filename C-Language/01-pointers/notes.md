---
title: Pointers
priority: 1
jd: C / C++, Data structures and algorithms
---
## Keywords to say
address and type · `*` follow, `&` take the address · arithmetic in elements · an array **decays** to a pointer · pass the length as well · pointer to pointer: change the caller's pointer · null, dangling, wild · `void *` · `const` from right to left · never return the address of a local variable

## 30-second answer
A pointer is a variable that holds an address, and its **type** says how large the target is, so `p + 1` moves by one element. An **array is not a pointer**: it has its own memory and `sizeof` gives the full size. But as a parameter it turns into a pointer to the first element, therefore I always pass the length. If a function is to change the caller's pointer, it needs a **pointer to pointer**. The three classic errors: null, dangling (memory already released) and wild (never initialised).

## Learn
### Basics
{{code: pointers.c#basics}}

{{code: pointers.c#arrays}}

### Pointer to pointer
Two typical uses: fill a pointer of the caller, and delete in a list without a special case.

{{code: pointers.c#double}}

### Reading declarations
| Declaration | Meaning |
|---|---|
| `const int *p` | value fixed, pointer may move |
| `int *const p` | pointer fixed, value may change |
| `int *a[5]` | array of 5 pointers |
| `int (*a)[5]` | pointer to an array of 5 |
| `int *f(void)` | function that returns a pointer |
| `int (*f)(void)` | pointer to a function |

Start at the name, look right, then left.

## Interview questions
### Call by value or call by reference: what does C have?
Only call by value. Each argument is copied, a pointer too. To change a variable of the caller, I pass its **address**: the address is copied, but it leads to the original, see `swap` above. A struct is copied completely, an array arrives as the address of its first element. Real references (`int &x`) exist only in C++.

### What is the difference between an array and a pointer?
Array: memory for the elements, cannot be assigned, `sizeof` is the total. Pointer: 8 bytes with an address, can point elsewhere. In most expressions the array becomes a pointer to its first element.

### Why does `sizeof` give 8 in the function?
`int a[10]` as a parameter **is** `int *a`. The length is lost.

### What are null, dangling and wild pointers?
Null: deliberately points to nothing. Dangling: the target no longer exists. Wild: never initialised.

### What is a `void *`?
Address without a type. In C converts by itself to any other object pointer, but cannot be followed or used for arithmetic without a cast. Used for `malloc`, `qsort`, callbacks.

### When do you need a pointer to pointer?
To change the caller's pointer, for lists, and for an array of strings (`char **argv`).

### `*p++`, `(*p)++`, `++*p`?
First: read the value, then the **pointer** moves. Second and third: the **value** increases.

### Can you subtract pointers?
Yes, within the same array. The result is in elements, type `ptrdiff_t`. Between different objects: undefined.

### What happens if you follow `NULL`?
Undefined. In a normal program usually a segmentation fault, because page 0 is not mapped. On a microcontroller there may really be memory there.

### Difference between `char *s = "abc"` and `char s[] = "abc"`?
First: pointer to constant text, writing is undefined. Second: own copy that can be changed.

### What does `restrict` mean?
A promise that the memory is reached only through this pointer. The compiler can optimise better. If the promise is wrong: undefined.

### How do you pass a 2D array?
`void f(int rows, int cols, int a[rows][cols])`, or as one block with `a[r * cols + c]`.

## Traps
- `int* a, b;`: only `a` is a pointer.
- Address of a local variable returned.
- `sizeof(p)` instead of `sizeof(*p)` in `malloc`.

## Lead angle
For a driver or firmware team, say how you would test it: null, length 0, length 1, maximum length, unaligned address, and a buffer that ends exactly at the edge of a page. Then every access beyond it crashes at once.
