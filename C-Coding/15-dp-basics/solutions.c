#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>

// @@ robber
int rob(const int *houses, int n) {
    int before = 0, best = 0;                             /* best up to two back, best so far */
    for (int i = 0; i < n; i++) {
        int now = before + houses[i] > best ? before + houses[i] : best;
        before = best;
        best = now;
    }
    return best;
}

// @@ coins
int coin_change(const int *coins, int n, int amount) {
    int *best = malloc((amount + 1) * sizeof *best);
    if (!best) return -1;
    best[0] = 0;
    for (int s = 1; s <= amount; s++) {
        best[s] = amount + 1;                             /* means: not possible */
        for (int i = 0; i < n; i++)
            if (coins[i] <= s && best[s - coins[i]] + 1 < best[s]) best[s] = best[s - coins[i]] + 1;
    }
    int answer = best[amount] > amount ? -1 : best[amount];
    free(best);
    return answer;
}

// @@ partition
bool can_partition(const int *a, int n) {
    int total = 0;
    for (int i = 0; i < n; i++) total += a[i];
    if (total % 2) return false;
    bool *reachable = calloc(total / 2 + 1, sizeof *reachable);
    if (!reachable) return false;
    reachable[0] = true;
    for (int i = 0; i < n; i++)
        for (int s = total / 2; s >= a[i]; s--)           /* downwards: each number once */
            reachable[s] = reachable[s] || reachable[s - a[i]];
    bool answer = reachable[total / 2];
    free(reachable);
    return answer;
}

// @@ max-subarray
int max_subarray(const int *a, int n) {
    int here = a[0], best = a[0];                         /* not 0: all may be negative */
    for (int i = 1; i < n; i++) {
        here = here > 0 ? here + a[i] : a[i];             /* extend, or start new */
        if (here > best) best = here;
    }
    return best;
}

// @@ unique-paths
int unique_paths(int rows, int cols) {
    int row[100];                                         /* the question allows up to 100 */
    for (int c = 0; c < cols; c++) row[c] = 1;            /* one way along the top edge */
    for (int r = 1; r < rows; r++)
        for (int c = 1; c < cols; c++) row[c] += row[c - 1];   /* above + left */
    return row[cols - 1];
}
// @@ end

int main(void) {
    assert(rob((int[]){2, 7, 9, 3, 1}, 5) == 12 && rob(NULL, 0) == 0 && rob((int[]){2, 1, 1, 2}, 4) == 4);
    assert(coin_change((int[]){1, 2, 5}, 3, 11) == 3 && coin_change((int[]){2}, 1, 3) == -1);
    assert(coin_change((int[]){1}, 1, 0) == 0 && coin_change((int[]){1, 3, 4}, 3, 6) == 2);
    assert(can_partition((int[]){1, 5, 11, 5}, 4) && !can_partition((int[]){1, 2, 3, 5}, 4) && !can_partition((int[]){2, 2, 1, 1, 8}, 5));
    assert(max_subarray((int[]){-2, 1, -3, 4, -1, 2, 1, -5, 4}, 9) == 6 && max_subarray((int[]){-3, -1, -2}, 3) == -1);
    assert(unique_paths(3, 7) == 28 && unique_paths(1, 1) == 1);
    return 0;
}
