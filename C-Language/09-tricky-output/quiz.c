#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static int calls;
static int yes(void) { ++calls; return 1; }

// @@ boundary
int bad_percent(uint32_t used, uint32_t total) {            // correct for all small numbers
    return (int)(used * 100 / total);                       // used * 100 wraps from 42,949,673 on
}
int percent(uint32_t used, uint32_t total) {
    if (total == 0) return 0;                               // decided and written down
    return (int)((uint64_t)used * 100 / total);
}
// @@ end

int main(void) {
    // @@ quiz
    assert(sizeof('a') == sizeof(int));                     // a character constant is an int in C
    assert(sizeof("abc") == 4 && strlen("abc") == 3);
    assert(010 == 8);                                       // leading zero: octal
    assert(5 / 2 * 2.0 == 4.0 && 5 / 2.0 * 2 == 5.0);       // integer division cuts off first
    assert(-7 / 2 == -3 && -7 % 2 == -1);                   // towards zero

    uint8_t a = 200, b = 100;
    assert(a + b == 300 && (uint8_t)(a + b) == 44);         // calculated as int, cut off when stored
    assert((unsigned)-1 > 1u);                              // this is what -1 < 1u compares

    int i = 5;
    size_t n = sizeof(i++);                                 // only the type matters: not executed
    assert(n == 4 && i == 5);
    int zero = 0, r = zero && yes();                        // short circuit: yes() is never called
    assert(r == 0 && calls == 0);

    int list[5] = {1, 2};                                   // the rest becomes 0
    assert(list[1] == 2 && list[4] == 0 && 2[list] == list[2]);
    int length = snprintf(NULL, 0, "%d", 1000);             // characters needed
    assert(length == 4 && strcmp("ab" "cd", "abcd") == 0);  // neighbouring texts are joined

    float f = 0.1f;
    assert(f != 0.1 && 0.5f == 0.5);                        // 0.5 is exact, 0.1 is not
    unsigned round = 0;
    for (unsigned k = 3; k-- > 0;) round = round * 10 + k;  // backwards with unsigned: 2 1 0
    assert(round == 210);
    // @@ end

    assert(bad_percent(50, 200) == 25 && percent(50, 200) == 25);
    const uint32_t big = 3000000000u;
    assert(percent(big, big) == 100 && bad_percent(big, big) != 100);       // found by the maximum
    assert(percent(0, 5) == 0 && percent(5, 0) == 0 && percent(1, UINT32_MAX) == 0);
    puts("ok");
    return 0;
}
