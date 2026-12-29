#include <assert.h>
#include <stdalign.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

// @@ alloc
typedef struct Block {
    size_t size;                    // usable bytes after this header
    int free;
    struct Block *next;             // the block behind it in memory
} Block;

static alignas(max_align_t) unsigned char memory[4096];
static Block *first = NULL;

#define ALIGN(n) (((n) + alignof(max_align_t) - 1) / alignof(max_align_t) * alignof(max_align_t))
#define HEAD ALIGN(sizeof(Block))

void *my_malloc(size_t n) {
    if (n == 0 || n > sizeof memory) return NULL;
    n = ALIGN(n);
    if (!first) {
        first = (Block *)memory;
        *first = (Block){sizeof memory - HEAD, 1, NULL};
    }
    for (Block *b = first; b; b = b->next) {            // first fit
        if (!b->free || b->size < n) continue;
        if (b->size >= n + HEAD + ALIGN(1)) {           // large enough to divide
            Block *rest = (Block *)((unsigned char *)b + HEAD + n);
            *rest = (Block){b->size - n - HEAD, 1, b->next};
            b->size = n;
            b->next = rest;
        }
        b->free = 0;
        return (unsigned char *)b + HEAD;
    }
    return NULL;
}

void my_free(void *p) {
    if (!p) return;
    Block *b = (Block *)((unsigned char *)p - HEAD);    // the header lies just before
    assert(!b->free && "double free");
    b->free = 1;
    for (b = first; b; b = b->next)                     // merge free neighbours
        while (b->free && b->next && b->next->free) {
            b->size += HEAD + b->next->size;
            b->next = b->next->next;
        }
}
// @@ end

int main(void) {
    char *a = my_malloc(100), *b = my_malloc(200), *c = my_malloc(50);
    assert(a && b && c && (size_t)a % alignof(max_align_t) == 0);
    memset(a, 'a', 100); memset(b, 'b', 200); memset(c, 'c', 50);
    assert(a[99] == 'a' && b[0] == 'b' && b[199] == 'b' && c[0] == 'c');

    my_free(b);
    char *d = my_malloc(150);                           // fits into the hole of b
    assert(d == b);
    assert(my_malloc(4000) == NULL);                    // enough free in total, but not in one piece
    my_free(a); my_free(c); my_free(d); my_free(NULL);
    assert(first->free && first->next == NULL);         // merged into one block again
    void *all = my_malloc(4000);
    assert(all && my_malloc(100) == NULL);
    my_free(all);
    puts("ok");
    return 0;
}
