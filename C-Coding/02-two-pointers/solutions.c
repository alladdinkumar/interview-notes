#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ two-sum-sorted
bool two_sum_sorted(const int *a, int n, int target, int out[2]) {
    int left = 0, right = n - 1;
    while (left < right) {
        int total = a[left] + a[right];
        if (total == target) {
            out[0] = left + 1;                            /* counts from 1 */
            out[1] = right + 1;
            return true;
        }
        if (total < target) left++; else right--;
    }
    return false;
}

// @@ three-sum
static int by_value(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

/* Sorts a. Writes at most max triples into out and returns how many. */
int three_sum(int *a, int n, int out[][3], int max) {
    int count = 0;
    qsort(a, n, sizeof *a, by_value);
    for (int i = 0; i < n && a[i] <= 0; i++) {
        if (i && a[i] == a[i - 1]) continue;              /* already done */
        int left = i + 1, right = n - 1;
        while (left < right && count < max) {
            int total = a[i] + a[left] + a[right];
            if (total < 0) left++;
            else if (total > 0) right--;
            else {
                memcpy(out[count++], (int[]){a[i], a[left], a[right]}, 3 * sizeof(int));
                left++;
                while (left < right && a[left] == a[left - 1]) left++;
            }
        }
    }
    return count;
}

// @@ most-water
int most_water(const int *h, int n) {
    int left = 0, right = n - 1, best = 0;
    while (left < right) {
        int low = h[left] < h[right] ? h[left] : h[right];
        if ((right - left) * low > best) best = (right - left) * low;
        if (h[left] < h[right]) left++; else right--;     /* move the shorter wall */
    }
    return best;
}

// @@ remove-duplicates
int remove_duplicates(int *a, int n) {
    int write = 0;
    for (int read = 0; read < n; read++)
        if (write == 0 || a[read] != a[write - 1]) a[write++] = a[read];
    return write;
}

// @@ trap-water
int trap(const int *h, int n) {
    int left = 0, right = n - 1, max_left = 0, max_right = 0, water = 0;
    while (left < right) {
        if (h[left] < h[right]) {                         /* the right side is high enough */
            if (h[left] > max_left) max_left = h[left];
            water += max_left - h[left++];
        } else {
            if (h[right] > max_right) max_right = h[right];
            water += max_right - h[right--];
        }
    }
    return water;
}
// @@ end

int main(void) {
    int out[2], triples[8][3], a[] = {-1, 0, 1, 2, -1, -4}, d[] = {0, 0, 1, 1, 1, 2, 2, 3};
    assert(two_sum_sorted((int[]){2, 7, 11, 15}, 4, 9, out) && out[0] == 1 && out[1] == 2);
    assert(!two_sum_sorted(NULL, 0, 9, out));
    assert(three_sum(a, 6, triples, 8) == 2);
    assert(!memcmp(triples, (int[2][3]){{-1, -1, 2}, {-1, 0, 1}}, 6 * sizeof(int)));
    assert(most_water((int[]){1, 8, 6, 2, 5, 4, 8, 3, 7}, 9) == 49);
    assert(remove_duplicates(d, 8) == 4 && d[0] == 0 && d[3] == 3);
    assert(trap((int[]){0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1}, 12) == 6 && trap(NULL, 0) == 0);
    return 0;
}
