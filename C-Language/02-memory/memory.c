#include <assert.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

// @@ grow
typedef struct { int *data; size_t size, capacity; } Vector;

int push(Vector *v, int x) {
    if (v->size == v->capacity) {
        size_t bigger = v->capacity ? v->capacity * 2 : 4;
        int *p = realloc(v->data, bigger * sizeof *p);      // own variable: on failure the old one lives
        if (!p) return -1;
        v->data = p;
        v->capacity = bigger;
    }
    v->data[v->size++] = x;
    return 0;
}
// @@ end

// @@ pool
enum { BLOCK = 32, COUNT = 4 };
typedef union { max_align_t aligned; unsigned char bytes[BLOCK * COUNT]; } Memory;
typedef struct { Memory memory; void *free_list; } Pool;

void pool_init(Pool *p) {
    p->free_list = NULL;
    for (int i = COUNT - 1; i >= 0; --i) {
        void **block = (void **)(p->memory.bytes + i * BLOCK);
        *block = p->free_list;                              // a free block holds the address of the next
        p->free_list = block;
    }
}
void *pool_get(Pool *p) {                                   // O(1), never asks the system
    void **block = p->free_list;
    if (block) p->free_list = *block;
    return block;
}
void pool_put(Pool *p, void *block) {
    *(void **)block = p->free_list;
    p->free_list = block;
}
// @@ end

// @@ cleanup
static int calls, fail_at, in_use;                          // allocator for tests: fails at call number n
static void *get(size_t n) {
    if (++calls == fail_at) return NULL;
    ++in_use;
    return malloc(n);
}
static void give(void *p) { if (p) --in_use; free(p); }

int start(void) {
    int result = -1;
    char *input = NULL, *output = NULL;
    if (!(input = get(100))) goto done;
    if (!(output = get(100))) goto done;
    result = 0;                                             // the real work would be here
done:                                                       // one exit for success and failure
    give(output);
    give(input);
    return result;
}
// @@ end

int main(void) {
    Vector v = {0};
    for (int i = 0; i < 100; ++i) assert(push(&v, i) == 0);
    assert(v.size == 100 && v.capacity == 128 && v.data[99] == 99);
    free(v.data);

    static Pool pool;
    pool_init(&pool);
    void *b[COUNT];
    for (int i = 0; i < COUNT; ++i) assert((b[i] = pool_get(&pool)) != NULL);
    assert(pool_get(&pool) == NULL);                        // empty: says so, does not block
    pool_put(&pool, b[2]);
    assert(pool_get(&pool) == b[2]);
    assert((char *)b[1] - (char *)b[0] == BLOCK);

    for (fail_at = 1; fail_at <= 3; ++fail_at) {            // fail at 1, at 2, and not at all
        calls = 0;
        assert(start() == (fail_at == 3 ? 0 : -1));
        assert(in_use == 0);                                // never a leak
    }
    puts("ok");
    return 0;
}
