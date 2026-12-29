#include <assert.h>
#include <stdbool.h>

// @@ binary-search
int lower_bound(const int *a, int n, int target) {
    int left = 0, right = n;
    while (left < right) {
        int mid = left + (right - left) / 2;              /* cannot overflow */
        if (a[mid] >= target) right = mid;                /* mid may be the answer */
        else left = mid + 1;
    }
    return left;
}
int search(const int *a, int n, int target) {
    int i = lower_bound(a, n, target);
    return i < n && a[i] == target ? i : -1;
}

// @@ first-last
static int upper_bound(const int *a, int n, int target) {
    int left = 0, right = n;
    while (left < right) {
        int mid = left + (right - left) / 2;
        if (a[mid] > target) right = mid;                 /* the only difference */
        else left = mid + 1;
    }
    return left;
}
void search_range(const int *a, int n, int target, int out[2]) {
    int first = lower_bound(a, n, target), last = upper_bound(a, n, target) - 1;
    out[0] = first <= last ? first : -1;
    out[1] = first <= last ? last : -1;
}

// @@ rotated
int search_rotated(const int *a, int n, int target) {
    int left = 0, right = n - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (a[mid] == target) return mid;
        if (a[left] <= a[mid]) {                          /* the left half is sorted */
            if (a[left] <= target && target < a[mid]) right = mid - 1;
            else left = mid + 1;
        } else {                                          /* the right half is sorted */
            if (a[mid] < target && target <= a[right]) left = mid + 1;
            else right = mid - 1;
        }
    }
    return -1;
}

// @@ min-speed
static bool enough(const int *piles, int n, int hours, int speed) {
    long long need = 0;
    for (int i = 0; i < n; i++) need += (piles[i] + (long long)speed - 1) / speed;
    return need <= hours;
}
int min_speed(const int *piles, int n, int hours) {
    int left = 1, right = 1;
    for (int i = 0; i < n; i++)
        if (piles[i] > right) right = piles[i];
    while (left < right) {
        int mid = left + (right - left) / 2;
        if (enough(piles, n, hours, mid)) right = mid;
        else left = mid + 1;
    }
    return left;
}
// @@ end

int main(void) {
    int a[] = {1, 2, 2, 2, 5, 9}, out[2];
    assert(search(a, 6, 5) == 4 && search(a, 6, 1) == 0 && search(a, 6, 9) == 5 && search(a, 6, 3) == -1 && search(a, 0, 1) == -1);
    search_range(a, 6, 2, out);
    assert(out[0] == 1 && out[1] == 3);
    search_range(a, 6, 4, out);
    assert(out[0] == -1 && out[1] == -1);
    int base[] = {0, 1, 2, 4, 5, 6, 7}, r[7];
    for (int cut = 0; cut < 7; cut++) {
        for (int i = 0; i < 7; i++) r[i] = base[(i + cut) % 7];
        for (int t = -1; t < 9; t++) {
            int want = -1;
            for (int i = 0; i < 7; i++) if (r[i] == t) want = i;
            assert(search_rotated(r, 7, t) == want);
        }
    }
    assert(min_speed((int[]){3, 6, 7, 11}, 4, 8) == 4 && min_speed((int[]){30, 11, 23, 4, 20}, 5, 6) == 23);
    return 0;
}
