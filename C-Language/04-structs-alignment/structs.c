#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// @@ padding
struct Loose { char a; int32_t b; char c; };                // 1 + 3 gap + 4 + 1 + 3 gap = 12
struct Tight { int32_t b; char a; char c; };                // 4 + 1 + 1 + 2 gap = 8

#pragma pack(push, 1)
struct Header { uint8_t type; uint32_t length; uint16_t check; };       // exactly 7 bytes
#pragma pack(pop)

_Static_assert(sizeof(struct Loose) == 12 && offsetof(struct Loose, b) == 4, "gap after a");
_Static_assert(sizeof(struct Tight) == 8, "sorted from large to small");
_Static_assert(sizeof(struct Header) == 7, "the protocol demands this layout");     // checked in the build
// @@ end

// @@ endian
int little_endian(void) { uint32_t x = 1; return *(unsigned char *)&x == 1; }

uint32_t read_be32(const uint8_t *p) {                      // works on every CPU and at every address
    return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3];
}
void write_be32(uint8_t *p, uint32_t v) {
    for (int i = 3; i >= 0; --i, v >>= 8) p[i] = (uint8_t)v;
}
uint32_t swap32(uint32_t v) { return v >> 24 | (v >> 8 & 0xFF00) | (v << 8 & 0xFF0000) | v << 24; }
// @@ end

// @@ patterns
typedef struct {                                            // tagged union: kind says what is valid
    enum { NUMBER, TEXT } kind;
    union { int64_t number; const char *text; };
} Value;

#define container_of(ptr, type, member) ((type *)((char *)(ptr) - offsetof(type, member)))
struct Link { struct Link *next; };
struct Job { int id; struct Link link; };                   // the list node sits inside the data

struct Message { size_t length; char text[]; };             // one malloc for header and content
struct Message *message(const char *s) {
    size_t n = strlen(s) + 1;
    struct Message *m = malloc(sizeof *m + n);
    if (m) { m->length = n - 1; memcpy(m->text, s, n); }
    return m;
}
// @@ end

int main(void) {
    uint8_t wire[4];
    write_be32(wire, 0x01020304);
    assert(wire[0] == 1 && wire[3] == 4 && read_be32(wire) == 0x01020304);
    assert(swap32(0x01020304) == 0x04030201);
    uint32_t direct;
    memcpy(&direct, wire, 4);                               // the safe way to look at bytes as a number
    assert(direct == (little_endian() ? 0x04030201u : 0x01020304u));

    Value v = {.kind = NUMBER, .number = 5};
    assert(v.kind == NUMBER && v.number == 5 && sizeof(v) == 16);
    v.kind = TEXT;
    v.text = "five";
    assert(strcmp(v.text, "five") == 0);

    struct Job job = {.id = 42};
    struct Link *found = &job.link;
    assert(container_of(found, struct Job, link)->id == 42);

    struct Message *m = message("hello");
    assert(m && m->length == 5 && strcmp(m->text, "hello") == 0 && sizeof *m == sizeof(size_t));
    free(m);
    puts("ok");
    return 0;
}
