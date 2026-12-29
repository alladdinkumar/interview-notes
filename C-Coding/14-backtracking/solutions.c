#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

typedef void (*Found)(const int *items, int count, void *context);   /* called for each solution */

// @@ subsets
/* path needs room for n numbers. */
void subsets(const int *a, int n, int start, int *path, int size, Found found, void *context) {
    found(path, size, context);
    for (int i = start; i < n; i++) {
        path[size] = a[i];                                /* choose; overwriting is the undo */
        subsets(a, n, i + 1, path, size + 1, found, context);
    }
}

// @@ permutations
static void swap(int *a, int *b) { int t = *a; *a = *b; *b = t; }

void permutations(int *a, int n, int first, Found found, void *context) {
    if (first == n) { found(a, n, context); return; }
    for (int i = first; i < n; i++) {
        swap(&a[first], &a[i]);
        permutations(a, n, first + 1, found, context);
        swap(&a[first], &a[i]);
    }
}

// @@ combination-sum
/* a is sorted, all values > 0. path needs target / a[0] places. */
void combination_sum(const int *a, int n, int start, int rest, int *path, int size, Found found, void *context) {
    if (rest == 0) { found(path, size, context); return; }
    for (int i = start; i < n && a[i] <= rest; i++) {     /* too large: stop */
        path[size] = a[i];
        combination_sum(a, n, i, rest - a[i], path, size + 1, found, context);   /* i again */
    }
}

// @@ word-search
static bool walk(char *b, int rows, int cols, int r, int c, const char *word) {
    if (!*word) return true;
    if (r < 0 || c < 0 || r >= rows || c >= cols || b[r * cols + c] != *word) return false;
    b[r * cols + c] = '#';                                /* on the path now */
    bool found = walk(b, rows, cols, r + 1, c, word + 1) || walk(b, rows, cols, r - 1, c, word + 1)
              || walk(b, rows, cols, r, c + 1, word + 1) || walk(b, rows, cols, r, c - 1, word + 1);
    b[r * cols + c] = *word;                              /* undo, also after success */
    return found;
}
bool exist(char *b, int rows, int cols, const char *word) {
    for (int i = 0; i < rows * cols; i++)
        if (walk(b, rows, cols, i / cols, i % cols, word)) return true;
    return false;
}

// @@ queens
/* Each mask has a 1 for every attacked column of the current row. Counts all solutions. */
int queens(int n, unsigned columns, unsigned falling, unsigned rising) {
    unsigned all = (1u << n) - 1, free_places = all & ~(columns | falling | rising);
    int count = 0;
    if (columns == all) return 1;                         /* a queen in every column */
    while (free_places) {
        unsigned place = free_places & -free_places;      /* the lowest free place */
        free_places ^= place;
        count += queens(n, columns | place, (falling | place) << 1, (rising | place) >> 1);
    }
    return count;
}
// @@ end

typedef struct { int calls, sum; } Seen;
static void note_solution(const int *items, int count, void *context) {
    Seen *t = context;
    t->calls++;
    for (int i = 0; i < count; i++) t->sum += items[i];
}

int main(void) {
    int a[] = {1, 2, 3, 4}, path[8];
    Seen t = {0, 0};
    subsets(a, 4, 0, path, 0, note_solution, &t);
    assert(t.calls == 16 && t.sum == 8 * 10);             /* each number is in half of the subsets */
    t = (Seen){0, 0};
    permutations(a, 4, 0, note_solution, &t);
    assert(t.calls == 24 && t.sum == 24 * 10 && a[0] == 1 && a[3] == 4);
    t = (Seen){0, 0};
    combination_sum((int[]){2, 3, 6, 7}, 4, 0, 7, path, 0, note_solution, &t);
    assert(t.calls == 2 && t.sum == 14);
    char b[] = "ABCE" "SFCS" "ADEE";
    assert(exist(b, 3, 4, "ABCCED") && exist(b, 3, 4, "SEE") && !exist(b, 3, 4, "ABCB") && b[0] == 'A');
    int want[] = {1, 0, 0, 2, 10, 4, 40, 92};
    for (int n = 1; n <= 8; n++) assert(queens(n, 0, 0, 0) == want[n - 1]);
    return 0;
}
