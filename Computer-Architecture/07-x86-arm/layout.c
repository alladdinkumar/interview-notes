#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

// @@ layout
int first_byte_is_smallest(void) {              // little endian?
    uint32_t n = 0x01020304;
    unsigned char bytes[4];
    memcpy(bytes, &n, 4);
    return bytes[0] == 4;
}

uint32_t to_network(uint32_t n) {               // works on every machine: largest byte first
    unsigned char b[4] = {(unsigned char)(n >> 24), (unsigned char)(n >> 16), (unsigned char)(n >> 8), (unsigned char)n};
    uint32_t out;
    memcpy(&out, b, 4);
    return out;
}

int is_end_wrong(char c) { return c == -1; }    // never true where char is unsigned (ARM Linux)
int is_end_right(int c) { return c == -1; }     // getchar() returns int for this reason
// @@ end

struct Mixed { char a; double b; char c; };     // padding for alignment: 24 bytes, not 10
struct Sorted { double b; char a, c; };         // the same data in 16 bytes

int main(void) {
    assert(first_byte_is_smallest() == 1);      // true for x86 and for ARM in practice
    uint32_t n = to_network(0x01020304);
    assert(((unsigned char *)&n)[0] == 1);
    assert(sizeof(struct Mixed) == 24 && sizeof(struct Sorted) == 16);
    assert(is_end_wrong((char)0xFF) == (CHAR_MIN < 0));
    assert(is_end_right(-1) && !is_end_right(0xFF));
    printf("char is %s, long has %zu bytes, pointer %zu\n", CHAR_MIN < 0 ? "signed" : "unsigned", sizeof(long), sizeof(void *));
    return 0;
}
