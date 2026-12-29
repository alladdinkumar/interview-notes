#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ subarray-sum
/* O(n^2) time, O(1) memory. With the hash map of topic 1 it becomes O(n). */
int subarray_sum_simple(const int *a, int n, int k) {
    int count = 0;
    for (int i = 0; i < n; i++) {
        long long total = 0;
        for (int j = i; j < n; j++) count += (total += a[j]) == k;
    }
    return count;
}

/* O(n) when all |a[i]| <= limit: an array with an offset is the map. */
int subarray_sum(const int *a, int n, int k, int limit) {
    int reach = n * limit, total = reach, count = 0;      /* total is shifted by reach */
    int *seen = calloc(2 * (size_t)reach + 1, sizeof *seen);
    if (!seen) return -1;
    seen[total] = 1;                                      /* the empty prefix */
    for (int i = 0; i < n; i++) {
        total += a[i];
        int wanted = total - k;
        if (wanted >= 0 && wanted <= 2 * reach) count += seen[wanted];
        seen[total]++;
    }
    free(seen);
    return count;
}

// @@ product-except-self
void product_except_self(const int *a, int n, int *out) {
    int left = 1, right = 1;
    for (int i = 0; i < n; i++) {
        out[i] = left;                                    /* everything on the left */
        left *= a[i];
    }
    for (int i = n - 1; i >= 0; i--) {
        out[i] *= right;                                  /* times the right side */
        right *= a[i];
    }
}

// @@ balanced-array
int longest_balanced(const int *bits, int n) {
    int *first = malloc((2 * (size_t)n + 1) * sizeof *first);
    int total = n, best = 0;                              /* shifted by n */
    if (!first) return -1;
    for (int i = 0; i <= 2 * n; i++) first[i] = -2;       /* -2: not seen yet */
    first[total] = -1;
    for (int i = 0; i < n; i++) {
        total += bits[i] ? 1 : -1;
        if (first[total] == -2) first[total] = i;
        else if (i - first[total] > best) best = i - first[total];
    }
    free(first);
    return best;
}

// @@ car-pooling
bool car_pooling(int trips[][3], int n, int capacity) {
    int change[1001] = {0}, on_board = 0;                 /* places 0 to 1000 */
    for (int i = 0; i < n; i++) {
        change[trips[i][1]] += trips[i][0];
        change[trips[i][2]] -= trips[i][0];
    }
    for (int place = 0; place <= 1000; place++)
        if ((on_board += change[place]) > capacity) return false;
    return true;
}
// @@ end

int main(void) {
    int out[4], trips[2][3] = {{2, 1, 5}, {3, 3, 7}};
    assert(subarray_sum((int[]){1, 1, 1}, 3, 2, 1) == 2 && subarray_sum((int[]){1, -1, 0}, 3, 0, 1) == 3);
    srand(1);
    for (int round = 0; round < 500; round++) {
        int a[8], n = 1 + rand() % 8, k = rand() % 9 - 4;
        for (int i = 0; i < n; i++) a[i] = rand() % 7 - 3;
        assert(subarray_sum(a, n, k, 3) == subarray_sum_simple(a, n, k));
    }
    product_except_self((int[]){1, 2, 3, 4}, 4, out);
    assert(!memcmp(out, (int[]){24, 12, 8, 6}, sizeof out));
    assert(longest_balanced((int[]){0, 0, 1, 0, 0, 1, 1, 0}, 8) == 6 && longest_balanced((int[]){1, 1}, 2) == 0);
    assert(!car_pooling(trips, 2, 4) && car_pooling(trips, 2, 5));
    return 0;
}
