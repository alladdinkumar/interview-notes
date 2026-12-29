#include <assert.h>
#include <stdlib.h>
#include <string.h>

static void swap(int *a, int *b) { int t = *a; *a = *b; *b = t; }

// @@ merge-sort
void merge_sort(int *a, int n, int *buffer) {             /* buffer needs n places */
    if (n < 2) return;
    int middle = n / 2, i = 0, j = middle, out = 0;
    merge_sort(a, middle, buffer);
    merge_sort(a + middle, n - middle, buffer);
    while (i < middle && j < n) buffer[out++] = a[j] < a[i] ? a[j++] : a[i++];   /* equal: left first */
    while (i < middle) buffer[out++] = a[i++];
    while (j < n) buffer[out++] = a[j++];
    memcpy(a, buffer, n * sizeof *a);
}

// @@ quick-sort
static void split(int *a, int n, int *left, int *right) { /* a[left..right] equal the pivot */
    int pivot = a[rand() % n], i = 0;
    *left = 0;
    *right = n - 1;
    while (i <= *right) {
        if (a[i] < pivot) swap(&a[i++], &a[(*left)++]);
        else if (a[i] > pivot) swap(&a[i], &a[(*right)--]);
        else i++;
    }
}
void quick_sort(int *a, int n) {
    while (n > 1) {
        int left, right;
        split(a, n, &left, &right);
        int larger = n - right - 1;
        if (left < larger) {                              /* recursion on the small side only */
            quick_sort(a, left);
            a += right + 1;
            n = larger;
        } else {
            quick_sort(a + right + 1, larger);
            n = left;
        }
    }
}

// @@ quick-select
int kth_smallest(int *a, int n, int k) {                  /* k counts from 1, changes a */
    for (int want = k - 1;;) {
        int left, right;
        split(a, n, &left, &right);
        if (want < left) {
            n = left;                                     /* follow one side only */
        } else if (want > right) {
            a += right + 1;
            n -= right + 1;
            want -= right + 1;
        } else {
            return a[want];
        }
    }
}

// @@ sort-colors
void sort_colors(int *a, int n) {
    int zeros = 0, i = 0, twos = n - 1;
    while (i <= twos) {
        if (a[i] == 0) swap(&a[i++], &a[zeros++]);
        else if (a[i] == 2) swap(&a[i], &a[twos--]);      /* i stays: not checked yet */
        else i++;
    }
}
// @@ end

static int compare(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

int main(void) {
    enum { BIG = 100000 };
    static int a[BIG], b[BIG], want[BIG], buffer[BIG];
    srand(1);
    for (int round = 0; round < 300; round++) {
        int n = round < 2 ? BIG : rand() % 20;
        for (int i = 0; i < n; i++) want[i] = a[i] = b[i] = round == 0 ? i : round == 1 ? 7 : rand() % 19 - 9;
        qsort(want, n, sizeof *want, compare);
        merge_sort(a, n, buffer);
        quick_sort(b, n);
        assert(!memcmp(a, want, n * sizeof *a) && !memcmp(b, want, n * sizeof *b));
        if (n) {
            int k = 1 + rand() % n;
            assert(kth_smallest(b, n, k) == want[k - 1]);
        }
    }
    int c[] = {2, 0, 2, 1, 1, 0};
    sort_colors(c, 6);
    assert(!memcmp(c, (int[]){0, 0, 1, 1, 2, 2}, sizeof c));
    return 0;
}
