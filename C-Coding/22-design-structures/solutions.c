#include <assert.h>
#include <pthread.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ lru
enum { KEYS = 1000, CAPACITY = 3 };                       /* keys 0 to 999 */
typedef struct Node { int key, value; struct Node *before, *after; } Node;
typedef struct { Node nodes[CAPACITY], ring, *where[KEYS]; int used; } Cache;

static void unlink_node(Node *n) { n->before->after = n->after; n->after->before = n->before; }
static void to_front(Cache *c, Node *n) {
    n->before = &c->ring;
    n->after = c->ring.after;
    n->after->before = c->ring.after = n;
}
void cache_init(Cache *c) {
    memset(c, 0, sizeof *c);
    c->ring.before = c->ring.after = &c->ring;            /* ring.after is the newest */
}
bool cache_get(Cache *c, int key, int *value) {
    Node *n = c->where[key];
    if (!n) return false;
    unlink_node(n);
    to_front(c, n);
    *value = n->value;
    return true;
}
void cache_put(Cache *c, int key, int value) {
    Node *n = c->where[key];
    if (n) {
        unlink_node(n);
    } else if (c->used < CAPACITY) {
        n = &c->nodes[c->used++];
    } else {
        n = c->ring.before;                               /* reuse the oldest node */
        unlink_node(n);
        c->where[n->key] = NULL;                          /* out of BOTH structures */
    }
    n->key = key;
    n->value = value;
    c->where[key] = n;
    to_front(c, n);
}

// @@ random-set
typedef struct { int items[KEYS], place[KEYS], count; } RandomSet;   /* place: index + 1, 0 = absent */

bool rs_insert(RandomSet *s, int x) {
    if (s->place[x]) return false;
    s->items[s->count++] = x;
    s->place[x] = s->count;
    return true;
}
bool rs_remove(RandomSet *s, int x) {
    if (!s->place[x]) return false;
    int last = s->items[--s->count];
    s->items[s->place[x] - 1] = last;                     /* the last one fills the gap */
    s->place[last] = s->place[x];
    s->place[x] = 0;                                      /* last: x may be the last one itself */
    return true;
}
int rs_random(const RandomSet *s) { return s->items[rand() % s->count]; }

// @@ time-store
typedef struct { int time, value; } Entry;                /* the history of ONE key */

/* The last entry that is not later than time, or NULL. A map from key to history completes it. */
const Entry *value_at(const Entry *history, int count, int time) {
    int left = 0, right = count;
    while (left < right) {                                /* first entry that is later */
        int mid = left + (right - left) / 2;
        if (history[mid].time > time) right = mid;
        else left = mid + 1;
    }
    return left ? &history[left - 1] : NULL;
}

// @@ blocking-queue
enum { SLOTS = 2 };
typedef struct {
    int items[SLOTS], head, size;
    bool closed;
    pthread_mutex_t lock;
    pthread_cond_t not_empty, not_full;
} BlockingQueue;

#define BLOCKING_QUEUE_INIT {.lock = PTHREAD_MUTEX_INITIALIZER, \
                             .not_empty = PTHREAD_COND_INITIALIZER, .not_full = PTHREAD_COND_INITIALIZER}

bool bq_put(BlockingQueue *q, int x) {                    /* false: the queue was closed */
    pthread_mutex_lock(&q->lock);
    while (q->size == SLOTS && !q->closed)                /* a loop, not "if" */
        pthread_cond_wait(&q->not_full, &q->lock);
    bool ok = !q->closed;
    if (ok) q->items[(q->head + q->size++) % SLOTS] = x;
    pthread_mutex_unlock(&q->lock);
    pthread_cond_signal(&q->not_empty);
    return ok;
}
bool bq_get(BlockingQueue *q, int *x) {                   /* false: closed and empty */
    pthread_mutex_lock(&q->lock);
    while (q->size == 0 && !q->closed)
        pthread_cond_wait(&q->not_empty, &q->lock);
    bool ok = q->size > 0;
    if (ok) {
        *x = q->items[q->head];
        q->head = (q->head + 1) % SLOTS;
        q->size--;
    }
    pthread_mutex_unlock(&q->lock);
    pthread_cond_signal(&q->not_full);
    return ok;
}
void bq_close(BlockingQueue *q) {
    pthread_mutex_lock(&q->lock);
    q->closed = true;
    pthread_mutex_unlock(&q->lock);
    pthread_cond_broadcast(&q->not_empty);
    pthread_cond_broadcast(&q->not_full);
}
// @@ end

static BlockingQueue queue = BLOCKING_QUEUE_INIT;
static void *produce(void *start) {
    for (int i = 0; i < 1000; i++) assert(bq_put(&queue, *(int *)start + i));
    return NULL;
}
static void *consume(void *seen) {
    for (int x; bq_get(&queue, &x);) ((char *)seen)[x]++;
    return NULL;
}

int main(void) {
    static Cache c;
    int v;
    cache_init(&c);
    cache_put(&c, 1, 10); cache_put(&c, 2, 20); cache_put(&c, 3, 30);
    assert(cache_get(&c, 1, &v) && v == 10);
    cache_put(&c, 4, 40);                                 /* 2 is the oldest now */
    assert(!cache_get(&c, 2, &v) && cache_get(&c, 1, &v) && cache_get(&c, 3, &v) && cache_get(&c, 4, &v));
    cache_put(&c, 1, 11); cache_put(&c, 5, 50);           /* 3 goes, 1 was just written */
    assert(!cache_get(&c, 3, &v) && cache_get(&c, 1, &v) && v == 11);
    static RandomSet s;
    assert(rs_insert(&s, 1) && !rs_insert(&s, 1) && rs_insert(&s, 2) && rs_remove(&s, 1) && !rs_remove(&s, 1) && rs_random(&s) == 2);
    assert(rs_remove(&s, 2) && s.count == 0 && rs_insert(&s, 2));
    Entry h[] = {{1, 100}, {4, 400}};
    assert(!value_at(h, 2, 0) && value_at(h, 2, 3)->value == 100 && value_at(h, 2, 4)->value == 400 && value_at(h, 2, 9)->value == 400);
    static char seen[3][3000];
    int starts[] = {0, 1000, 2000};
    pthread_t producers[3], consumers[3];
    for (int i = 0; i < 3; i++) pthread_create(&consumers[i], NULL, consume, seen[i]);
    for (int i = 0; i < 3; i++) pthread_create(&producers[i], NULL, produce, &starts[i]);
    for (int i = 0; i < 3; i++) pthread_join(producers[i], NULL);
    bq_close(&queue);
    for (int i = 0; i < 3; i++) pthread_join(consumers[i], NULL);
    for (int x = 0; x < 3000; x++) assert(seen[0][x] + seen[1][x] + seen[2][x] == 1);   /* exactly once */
    return 0;
}
