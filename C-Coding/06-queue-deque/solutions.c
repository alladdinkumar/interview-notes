#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ window-maximum
/* out needs n - k + 1 places. */
bool max_sliding_window(const int *a, int n, int k, int *out) {
    int *window = malloc((n ? n : 1) * sizeof *window);   /* indexes, their values fall */
    int head = 0, tail = 0;
    if (!window) return false;
    for (int i = 0; i < n; i++) {
        while (tail > head && a[window[tail - 1]] <= a[i]) tail--;
        window[tail++] = i;
        if (window[head] <= i - k) head++;                /* left the window */
        if (i >= k - 1) out[i - k + 1] = a[window[head]];
    }
    free(window);
    return true;
}

// @@ circular-queue
typedef struct { int *items; int capacity, head, size; } Queue;

bool queue_init(Queue *q, int capacity) {
    *q = (Queue){malloc(capacity * sizeof(int)), capacity, 0, 0};
    return q->items != NULL;
}
bool queue_push(Queue *q, int x) {
    if (q->size == q->capacity) return false;             /* full: the caller must wait */
    q->items[(q->head + q->size++) % q->capacity] = x;
    return true;
}
bool queue_pop(Queue *q, int *x) {
    if (q->size == 0) return false;
    *x = q->items[q->head];
    q->head = (q->head + 1) % q->capacity;
    q->size--;
    return true;
}
void queue_free(Queue *q) { free(q->items); q->items = NULL; }

// @@ queue-from-stacks
enum { MAX = 1000 };
typedef struct { int in[MAX], out[MAX], in_top, out_top; } TwoStacks;

bool ts_push(TwoStacks *q, int x) {
    if (q->in_top == MAX) return false;
    q->in[q->in_top++] = x;
    return true;
}
bool ts_pop(TwoStacks *q, int *x) {
    if (q->out_top == 0)                                  /* only when empty */
        while (q->in_top) q->out[q->out_top++] = q->in[--q->in_top];
    if (q->out_top == 0) return false;
    *x = q->out[--q->out_top];
    return true;
}

// @@ recent-calls
typedef struct { int times[3001]; int head, size; } Recent;   /* at most one call per ms */

int recent_ping(Recent *r, int t) {
    while (r->size && r->times[r->head] < t - 3000) {     /* first make room */
        r->head = (r->head + 1) % 3001;
        r->size--;
    }
    r->times[(r->head + r->size++) % 3001] = t;
    return r->size;
}
// @@ end

int main(void) {
    int out[6], x;
    assert(max_sliding_window((int[]){1, 3, -1, -3, 5, 3, 6, 7}, 8, 3, out));
    assert(!memcmp(out, (int[]){3, 3, 5, 5, 6, 7}, sizeof out));
    Queue q;
    assert(queue_init(&q, 2) && queue_push(&q, 1) && queue_push(&q, 2) && !queue_push(&q, 3));
    assert(queue_pop(&q, &x) && x == 1 && queue_push(&q, 3) && queue_pop(&q, &x) && x == 2);
    assert(queue_pop(&q, &x) && x == 3 && !queue_pop(&q, &x));
    queue_free(&q);
    static TwoStacks s;
    assert(ts_push(&s, 1) && ts_push(&s, 2) && ts_pop(&s, &x) && x == 1 && ts_push(&s, 3));
    assert(ts_pop(&s, &x) && x == 2 && ts_pop(&s, &x) && x == 3 && !ts_pop(&s, &x));
    static Recent r;
    assert(recent_ping(&r, 1) == 1 && recent_ping(&r, 100) == 2 && recent_ping(&r, 3001) == 3 && recent_ping(&r, 3002) == 3);
    return 0;
}
