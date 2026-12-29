#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

// @@ basics
uint32_t set(uint32_t x, int n)    { return x | 1u << n; }
uint32_t clear(uint32_t x, int n)  { return x & ~(1u << n); }
uint32_t toggle(uint32_t x, int n) { return x ^ 1u << n; }
bool     test(uint32_t x, int n)   { return x >> n & 1u; }

uint32_t mask(int width) { return width == 32 ? ~0u : (1u << width) - 1; }   // shift by 32 is undefined

uint32_t get_field(uint32_t reg, int at, int width) { return reg >> at & mask(width); }
uint32_t put_field(uint32_t reg, int at, int width, uint32_t value) {
    reg &= ~(mask(width) << at);                            // clear the field first
    return reg | (value & mask(width)) << at;               // then insert, other bits unchanged
}
// @@ end

// @@ tricks
int count_ones(uint32_t x) {
    int n = 0;
    for (; x; x &= x - 1) ++n;                              // removes the lowest set bit
    return n;
}
bool power_of_two(uint32_t x) { return x && !(x & (x - 1)); }
uint32_t lowest_bit(uint32_t x) { return x & (~x + 1); }    // the same as x & -x
size_t align_up(size_t x, size_t a) { return (x + a - 1) & ~(a - 1); }      // a: power of two

int single(const int *a, size_t n) {                        // every other number occurs twice
    int x = 0;
    for (size_t i = 0; i < n; ++i) x ^= a[i];
    return x;
}
uint32_t reverse_bits(uint32_t x) {                         // exchange halves: 16, 8, 4, 2, 1
    x = x >> 16 | x << 16;
    x = (x >> 8 & 0x00FF00FF) | (x & 0x00FF00FF) << 8;
    x = (x >> 4 & 0x0F0F0F0F) | (x & 0x0F0F0F0F) << 4;
    x = (x >> 2 & 0x33333333) | (x & 0x33333333) << 2;
    return (x >> 1 & 0x55555555) | (x & 0x55555555) << 1;
}
// @@ end

int main(void) {
    assert(set(0, 3) == 8 && clear(15, 0) == 14 && toggle(5, 0) == 4 && test(4, 2) && !test(4, 1));
    assert(set(0, 31) == 0x80000000u);
    assert(get_field(0xABCD, 4, 8) == 0xBC && put_field(0xFFFF, 4, 8, 0x12) == 0xF12F);
    assert(put_field(0, 0, 32, 7) == 7 && put_field(0, 4, 4, 0xFF) == 0xF0);    // too large: cut off

    assert(count_ones(0) == 0 && count_ones(0xFF) == 8 && count_ones(~0u) == 32);
    assert(count_ones(5 ^ 6) == 2);                         // number of differing bits
    assert(power_of_two(1) && power_of_two(1u << 31) && !power_of_two(0) && !power_of_two(6));
    assert(lowest_bit(12) == 4 && align_up(13, 8) == 16 && align_up(16, 8) == 16);
    assert(single((int[]){4, 1, 2, 1, 2}, 5) == 4);
    assert(reverse_bits(1) == 0x80000000u && reverse_bits(reverse_bits(12345)) == 12345);
    uint8_t small = 0x0F;
    assert(~small == -16 && (uint8_t)~small == 0xF0);       // small becomes an int first
    puts("ok");
    return 0;
}
