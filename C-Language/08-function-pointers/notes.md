---
title: Function pointers and testable C
priority: 2
jd: C / C++, OOP and design patterns, Test case design
---
## Keywords to say
address of a function · callback with `void *context` · `qsort` · table instead of `switch` · state machine as a table · struct of function pointers = interface · seam for tests: insert a fake · compare without subtraction · KUnit, Unity, CMocka

## 30-second answer
A function pointer holds the address of a function, so behaviour can be passed as a parameter. Typical uses: **callbacks** (`qsort`), **tables** in place of long `switch` blocks, **state machines**, and a struct full of function pointers as an **interface**, as in the drivers of the Linux kernel. As a tester I particularly like the last one: if clock, network and hardware are reached through such a struct, I insert a fake in the test. A callback needs a `void *context` as well, so that it can reach its data without global variables.

## Learn
### Callback and table
{{code: callbacks.c#callback}}

{{code: callbacks.c#machine}}

### Making C testable
{{code: callbacks.c#seam}}

### The same as a KUnit test (kernel, not run here)
```c
#include <kunit/test.h>

static void retry_delay_grows(struct kunit *test)
{
    KUNIT_EXPECT_EQ(test, retry_delay(0), 100);
    KUNIT_EXPECT_EQ(test, retry_delay(1), 200);
    KUNIT_EXPECT_EQ(test, retry_delay(63), 5000);     /* limit, no overflow */
}
static struct kunit_case retry_cases[] = { KUNIT_CASE(retry_delay_grows), {} };
static struct kunit_suite retry_suite = { .name = "retry", .test_cases = retry_cases };
kunit_test_suite(retry_suite);
```
Runs with `./tools/testing/kunit/kunit.py run`, without real hardware.

## Interview questions
### What is a function pointer, and how do you declare it?
`int (*f)(int, int);`. With `typedef int (*Operation)(int, int);` it becomes readable.

### Where have you seen them used?
`qsort`, `signal`, threads (`pthread_create`), interrupt table, `struct file_operations` in Linux.

### What is `void *context` for?
The callback receives its own data. Without it only global variables remain, and then two uses at the same time are impossible.

### Why must you not write `return a - b;` in the comparison?
Overflow with large values of different signs: the order becomes wrong. `(a > b) - (a < b)` is always right.

### How do you build "objects" in C?
Struct with data and pointer to a table of functions. It is exactly what C++ does with the vtable.

### What makes C code hard to test?
Global state, direct access to hardware, `static` functions, macros, no exceptions, memory errors that show up only later.

### How do you make it testable?
Separate logic from hardware, pass dependencies (function pointers or link-time replacement), small modules, state in a struct. Then build for the PC and run with sanitizers.

### How do you replace a function without changing the code?
With the linker: `-Wl,--wrap=malloc` calls `__wrap_malloc`. Or link another object file with the same names.

### Which test frameworks exist for C?
Unity with CMock (embedded), CMocka, Check, Criterion, KUnit for the kernel, or GoogleTest, which can call C.

### Are function pointers slow?
Slightly: indirect jump, no inlining. With good prediction 1 to 2 ns.

## Traps
- Calling a null pointer: check, or fill the table completely.
- Casting to another function type and calling: undefined.
- Table and `enum` out of step: designated initialisers `[STATE_IDLE] = …`.

## Lead angle
"How would you test a driver without hardware?" Answer in layers: logic as a unit test on the PC with a fake, integration in an emulator (QEMU), a small set on real boards, and there mostly time and error behaviour.
