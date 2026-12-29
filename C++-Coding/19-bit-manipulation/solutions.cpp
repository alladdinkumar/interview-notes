#include <bit>
#include <cassert>
#include <cstdint>
#include <random>
#include <vector>
using namespace std;

// @@ single-number
int singleNumber(const vector<int>& a) {
    int all = 0;
    for (int x : a) all ^= x;                               // equal values cancel each other
    return all;
}

// @@ count-bits
int countOnes(uint32_t x) {
    int ones = 0;
    for (; x; x &= x - 1) ++ones;                           // removes the lowest 1
    return ones;
}

// @@ field
constexpr uint32_t maskOf(unsigned low, unsigned width) {   // width 1 to 31
    return ((1u << width) - 1) << low;
}
constexpr uint32_t readField(uint32_t reg, unsigned low, unsigned width) {
    return (reg & maskOf(low, width)) >> low;
}
constexpr uint32_t writeField(uint32_t reg, unsigned low, unsigned width, uint32_t value) {
    return (reg & ~maskOf(low, width)) | ((value << low) & maskOf(low, width));   // clear, then set
}
static_assert(readField(0xABCD, 4, 4) == 0xC && writeField(0xABCD, 4, 4, 0x5) == 0xAB5D);

// @@ reverse-bits
uint32_t reverseBits(uint32_t x) {
    x = x >> 16 | x << 16;                                  // halves, then smaller and smaller parts
    x = (x & 0xFF00FF00) >> 8 | (x & 0x00FF00FF) << 8;
    x = (x & 0xF0F0F0F0) >> 4 | (x & 0x0F0F0F0F) << 4;
    x = (x & 0xCCCCCCCC) >> 2 | (x & 0x33333333) << 2;
    return (x & 0xAAAAAAAA) >> 1 | (x & 0x55555555) << 1;
}

// @@ add
int getSum(int a, int b) {
    uint32_t sum = (uint32_t)a, carry = (uint32_t)b;        // unsigned: overflow is defined
    while (carry) {
        uint32_t both = sum & carry;
        sum ^= carry;                                       // sum without carry
        carry = both << 1;
    }
    return (int)sum;
}
// @@ end

int main() {
    assert(singleNumber({4, 1, 2, 1, 2}) == 4);
    assert(writeField(0xFFFF, 8, 4, 0) == 0xF0FF && writeField(0, 4, 4, 0x1F) == 0xF0);    // extra bits are cut
    assert(reverseBits(1) == 0x80000000u && reverseBits(0x55555555) == 0xAAAAAAAA && reverseBits(0) == 0);
    mt19937 rng(1);
    for (int i = 0; i < 1000; ++i) {
        uint32_t x = rng();
        assert(countOnes(x) == popcount(x) && reverseBits(reverseBits(x)) == x);
        int a = (int)(rng() % 2000001) - 1000000, b = (int)(rng() % 2000001) - 1000000;
        assert(getSum(a, b) == a + b);
    }
}
