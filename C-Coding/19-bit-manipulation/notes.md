### In C
- Fixed widths from `<stdint.h>`: `uint32_t`, `uint8_t`. A plain `int` says too little.
- Hardware registers are `volatile uint32_t *`, so that the compiler does not remove or combine accesses.
- Bit fields in a `struct` look nice, but their order in memory depends on the compiler. For hardware and protocols use masks.
- C23 adds `<stdbit.h>`. GCC and Clang have `__builtin_popcount`.
