#include <assert.h>
#include <stdint.h>
#include <stdlib.h>

// @@ single-number
int single_number(const int *a, int n) {
    int all = 0;
    for (int i = 0; i < n; i++) all ^= a[i];              /* equal values cancel each other */
    return all;
}

// @@ count-bits
int count_ones(uint32_t x) {
    int ones = 0;
    for (; x; x &= x - 1) ones++;                         /* removes the lowest 1 */
    return ones;
}

// @@ field
#define FIELD_MASK(low, width) (((UINT32_C(1) << (width)) - 1) << (low))   /* width 1 to 31 */

uint32_t read_field(const volatile uint32_t *reg, unsigned low, unsigned width) {
    return (*reg & FIELD_MASK(low, width)) >> low;
}
void write_field(volatile uint32_t *reg, unsigned low, unsigned width, uint32_t value) {
    uint32_t x = *reg;                                    /* read once */
    x &= ~FIELD_MASK(low, width);                         /* clear the field */
    x |= (value << low) & FIELD_MASK(low, width);         /* set the new value */
    *reg = x;                                             /* write once */
}

// @@ reverse-bits
uint32_t reverse_bits(uint32_t x) {
    x = x >> 16 | x << 16;                                /* halves, then smaller and smaller parts */
    x = (x & 0xFF00FF00u) >> 8 | (x & 0x00FF00FFu) << 8;
    x = (x & 0xF0F0F0F0u) >> 4 | (x & 0x0F0F0F0Fu) << 4;
    x = (x & 0xCCCCCCCCu) >> 2 | (x & 0x33333333u) << 2;
    return (x & 0xAAAAAAAAu) >> 1 | (x & 0x55555555u) << 1;
}

// @@ add
int32_t add(int32_t a, int32_t b) {
    uint32_t sum = (uint32_t)a, carry = (uint32_t)b;      /* unsigned: overflow is defined */
    while (carry) {
        uint32_t both = sum & carry;
        sum ^= carry;                                     /* sum without carry */
        carry = both << 1;
    }
    return (int32_t)sum;
}
// @@ end

int main(void) {
    assert(single_number((int[]){4, 1, 2, 1, 2}, 5) == 4);
    assert(count_ones(0) == 0 && count_ones(0xFFFFFFFFu) == 32 && count_ones(0x55555555u) == 16);
    uint32_t reg = 0xABCD;
    assert(read_field(&reg, 4, 4) == 0xC);
    write_field(&reg, 4, 4, 0x5);
    assert(reg == 0xAB5D);
    write_field(&reg, 31, 1, 1);
    assert(reg == 0x8000AB5Du && read_field(&reg, 31, 1) == 1);
    assert(reverse_bits(1) == 0x80000000u && reverse_bits(0x55555555u) == 0xAAAAAAAAu);
    srand(1);
    for (int i = 0; i < 1000; i++) {
        int a = rand() - 16000, b = rand() - 16000;
        assert(add(a, b) == a + b && reverse_bits(reverse_bits((uint32_t)a)) == (uint32_t)a);
    }
    return 0;
}
