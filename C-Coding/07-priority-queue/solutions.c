#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>

typedef struct ListNode { int val; struct ListNode *next; } ListNode;

// @@ heap
typedef struct { int *a; int size, cap; } Heap;           /* min-heap, start with {0} */

bool heap_push(Heap *h, int x) {
    if (h->size == h->cap) {
        int cap = h->cap ? h->cap * 2 : 8;
        int *bigger = realloc(h->a, cap * sizeof *bigger);
        if (!bigger) return false;
        h->a = bigger;
        h->cap = cap;
    }
    int i = h->size++;
    for (; i && h->a[(i - 1) / 2] > x; i = (i - 1) / 2) h->a[i] = h->a[(i - 1) / 2];
    h->a[i] = x;
    return true;
}
int heap_pop(Heap *h) {                                   /* the heap must not be empty */
    int top = h->a[0], x = h->a[--h->size], i = 0;
    for (int child; (child = 2 * i + 1) < h->size; i = child) {
        if (child + 1 < h->size && h->a[child + 1] < h->a[child]) child++;
        if (h->a[child] >= x) break;
        h->a[i] = h->a[child];                            /* the smaller child moves up */
    }
    h->a[i] = x;
    return top;
}

// @@ kth-largest
bool kth_largest(const int *a, int n, int k, int *answer) {
    Heap best = {0};
    for (int i = 0; i < n; i++) {
        if (!heap_push(&best, a[i])) { free(best.a); return false; }
        if (best.size > k) heap_pop(&best);               /* the weakest goes */
    }
    *answer = best.a[0];
    free(best.a);
    return true;
}

// @@ top-k-frequent
typedef struct { int value, count; } Pair;

static int by_int(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}
static int by_count_down(const void *a, const void *b) {
    return ((const Pair *)b)->count - ((const Pair *)a)->count;
}

/* Sorts a. Writes up to k values into out and returns how many, or -1. */
int top_k_frequent(int *a, int n, int k, int *out) {
    Pair *p = malloc((n ? n : 1) * sizeof *p);
    int kinds = 0;
    if (!p) return -1;
    qsort(a, n, sizeof *a, by_int);                       /* equal values become neighbours */
    for (int i = 0; i < n; i++) {
        if (i == 0 || a[i] != a[i - 1]) p[kinds++] = (Pair){a[i], 0};
        p[kinds - 1].count++;
    }
    qsort(p, kinds, sizeof *p, by_count_down);
    if (k > kinds) k = kinds;
    for (int i = 0; i < k; i++) out[i] = p[i].value;
    free(p);
    return k;
}

// @@ merge-k
static ListNode *merge_two(ListNode *a, ListNode *b) {
    ListNode dummy = {0, NULL}, *tail = &dummy;
    while (a && b) {
        ListNode **smaller = a->val <= b->val ? &a : &b;
        tail = tail->next = *smaller;
        *smaller = tail->next;
    }
    tail->next = a ? a : b;
    return dummy.next;
}
ListNode *merge_k_lists(ListNode **lists, int k) {        /* pairs: O(n log k), no heap */
    if (k == 0) return NULL;
    for (int step = 1; step < k; step *= 2)
        for (int i = 0; i + step < k; i += 2 * step)
            lists[i] = merge_two(lists[i], lists[i + step]);
    return lists[0];
}

// @@ median-stream
typedef struct { Heap low, high; } Median;                /* low holds negated values */

bool median_add(Median *m, int x) {
    if (!heap_push(&m->low, -x) || !heap_push(&m->high, -heap_pop(&m->low))) return false;
    return m->high.size <= m->low.size || heap_push(&m->low, -heap_pop(&m->high));
}
double median_get(const Median *m) {
    if (m->low.size > m->high.size) return -m->low.a[0];
    return ((double)m->high.a[0] - m->low.a[0]) / 2;
}
// @@ end

int main(void) {
    srand(1);
    for (int round = 0; round < 200; round++) {
        int a[12], s[12], n = 1 + rand() % 12, k = 1 + rand() % n, answer;
        Heap h = {0};
        Median m = {0};
        for (int i = 0; i < n; i++) {
            s[i] = a[i] = rand() % 19 - 9;
            assert(heap_push(&h, a[i]) && median_add(&m, a[i]));
            qsort(s, i + 1, sizeof *s, by_int);
            assert(median_get(&m) == (s[i / 2] + s[(i + 1) / 2]) / 2.0);
        }
        for (int i = 0; i < n; i++) assert(heap_pop(&h) == s[i]);
        assert(kth_largest(a, n, k, &answer) && answer == s[n - k]);
        free(h.a); free(m.low.a); free(m.high.a);
    }
    int out[2], f[] = {3, 1, 2, 1, 2, 1};
    assert(top_k_frequent(f, 6, 2, out) == 2 && out[0] == 1 && out[1] == 2);
    ListNode a3 = {5, NULL}, a2 = {4, &a3}, a1 = {1, &a2}, b2 = {3, NULL}, b1 = {1, &b2}, c1 = {2, NULL};
    ListNode *lists[] = {&a1, &b1, &c1}, *n = merge_k_lists(lists, 3);
    for (int want = 0; want < 6; want++, n = n->next) assert((n->val == (int[]){1, 1, 2, 3, 4, 5}[want]));
    assert(!n && !merge_k_lists(NULL, 0));
    return 0;
}
