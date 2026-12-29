#include <assert.h>
#include <limits.h>
#include <stdlib.h>

typedef struct { int start, end; } Interval;

static int order(int x, int y) { return (x > y) - (x < y); }  /* no overflow, unlike x - y */
static int by_start(const void *a, const void *b) { return order(((const Interval *)a)->start, ((const Interval *)b)->start); }
static int by_end(const void *a, const void *b) { return order(((const Interval *)a)->end, ((const Interval *)b)->end); }

// @@ merge-intervals
int merge(Interval *a, int n) {                           /* in place, returns the new count */
    int count = 0;
    qsort(a, n, sizeof *a, by_start);
    for (int i = 0; i < n; i++) {
        if (count && a[i].start <= a[count - 1].end) {
            if (a[i].end > a[count - 1].end) a[count - 1].end = a[i].end;
        } else {
            a[count++] = a[i];
        }
    }
    return count;
}

// @@ keep-most
int fewest_removals(Interval *a, int n) {
    int kept = 0, last_end = INT_MIN;
    qsort(a, n, sizeof *a, by_end);                       /* earliest end first */
    for (int i = 0; i < n; i++)
        if (a[i].start >= last_end) {
            kept++;
            last_end = a[i].end;
        }
    return n - kept;
}

// @@ rooms
/* Sorting one copy by start and one by end gives the two sorted lists. */
int rooms_needed(Interval *by_starts, Interval *by_ends, int n) {
    int rooms = 0, freed = 0;
    qsort(by_starts, n, sizeof *by_starts, by_start);
    qsort(by_ends, n, sizeof *by_ends, by_end);
    for (int i = 0; i < n; i++) {
        if (by_starts[i].start < by_ends[freed].end) rooms++;   /* nobody has left yet */
        else freed++;                                     /* take over the free room */
    }
    return rooms;
}

// @@ jumps
int fewest_jumps(const int *a, int n) {
    int jumps = 0, end = 0, farthest = 0;
    for (int i = 0; i + 1 < n; i++) {
        if (i + a[i] > farthest) farthest = i + a[i];
        if (i == end) {                                   /* the current jump ends here */
            jumps++;
            end = farthest;
        }
    }
    return jumps;
}
// @@ end

int main(void) {
    Interval a[] = {{8, 10}, {1, 3}, {2, 6}, {15, 18}, {9, 9}};
    assert(merge(a, 5) == 3 && a[0].start == 1 && a[0].end == 6 && a[1].end == 10 && a[2].start == 15);
    Interval b[] = {{1, 100}, {2, 3}, {4, 5}}, c[] = {{1, 2}, {1, 2}, {1, 2}};
    assert(fewest_removals(b, 3) == 1 && fewest_removals(c, 3) == 2);
    Interval s[] = {{0, 30}, {5, 10}, {15, 20}}, e[] = {{0, 30}, {5, 10}, {15, 20}}, p[] = {{2, 3}, {1, 2}}, q[] = {{2, 3}, {1, 2}};
    assert(rooms_needed(s, e, 3) == 2 && rooms_needed(p, q, 2) == 1);
    assert(fewest_jumps((int[]){2, 3, 1, 1, 4}, 5) == 2 && fewest_jumps((int[]){0}, 1) == 0);
    return 0;
}
