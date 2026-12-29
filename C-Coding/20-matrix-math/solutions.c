#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ spiral
void spiral(int rows, int cols, int m[rows][cols], int *out) {
    int top = 0, bottom = rows - 1, left = 0, right = cols - 1;
    while (top <= bottom && left <= right) {
        for (int c = left; c <= right; c++) *out++ = m[top][c];
        for (int r = top + 1; r <= bottom; r++) *out++ = m[r][right];
        if (top < bottom && left < right) {               /* not for a single row or column */
            for (int c = right - 1; c >= left; c--) *out++ = m[bottom][c];
            for (int r = bottom - 1; r > top; r--) *out++ = m[r][left];
        }
        top++; bottom--; left++; right--;
    }
}

// @@ rotate
static void swap(int *a, int *b) { int t = *a; *a = *b; *b = t; }

void rotate(int n, int m[n][n]) {
    for (int r = 0; r < n; r++)
        for (int c = 0; c < r; c++) swap(&m[r][c], &m[c][r]);          /* only below the diagonal */
    for (int r = 0; r < n; r++)
        for (int c = 0; c < n / 2; c++) swap(&m[r][c], &m[r][n - 1 - c]);
}

// @@ zeroes
void set_zeroes(int rows, int cols, int m[rows][cols]) {
    bool first_col = false;
    for (int r = 0; r < rows; r++) {
        if (m[r][0] == 0) first_col = true;
        for (int c = 1; c < cols; c++)
            if (m[r][c] == 0) m[r][0] = m[0][c] = 0;      /* marks in the first row and column */
    }
    for (int r = rows - 1; r >= 0; r--) {                 /* the marks in row 0 are used last */
        for (int c = 1; c < cols; c++)
            if (m[r][0] == 0 || m[0][c] == 0) m[r][c] = 0;
        if (first_col) m[r][0] = 0;
    }
}

// @@ power
double power(double x, int n) {
    unsigned left = n < 0 ? 0u - (unsigned)n : (unsigned)n;   /* also right for INT_MIN */
    double result = 1;
    for (; left; left >>= 1, x *= x)                      /* x, x^2, x^4, x^8 ... */
        if (left & 1) result *= x;
    return n < 0 ? 1 / result : result;
}

// @@ primes
int count_primes(int n) {                                 /* primes smaller than n, or -1 */
    if (n < 3) return 0;
    char *crossed = calloc(n, 1);
    int count = 0;
    if (!crossed) return -1;
    for (long long p = 2; p < n; p++) {
        if (crossed[p]) continue;
        count++;
        for (long long x = p * p; x < n; x += p) crossed[x] = 1;
    }
    free(crossed);
    return count;
}
int gcd(int a, int b) {
    while (b) {
        int rest = a % b;
        a = b;
        b = rest;
    }
    return a;
}
// @@ end

int main(void) {
    int m[3][3] = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}}, w[2][4] = {{1, 2, 3, 4}, {5, 6, 7, 8}}, out[9];
    spiral(3, 3, m, out);
    assert(!memcmp(out, (int[]){1, 2, 3, 6, 9, 8, 7, 4, 5}, sizeof out));
    spiral(2, 4, w, out);
    assert(!memcmp(out, (int[]){1, 2, 3, 4, 8, 7, 6, 5}, 8 * sizeof(int)));
    rotate(3, m);
    assert(!memcmp(m, (int[]){7, 4, 1, 8, 5, 2, 9, 6, 3}, sizeof m));
    int z[3][4] = {{0, 1, 2, 0}, {3, 4, 5, 2}, {1, 3, 1, 5}};
    set_zeroes(3, 4, z);
    assert(!memcmp(z, (int[]){0, 0, 0, 0, 0, 4, 5, 0, 0, 3, 1, 0}, sizeof z));
    assert(power(2, 10) == 1024 && power(2, -2) == 0.25 && power(1, -2147483647 - 1) == 1);
    assert(count_primes(10) == 4 && count_primes(2) == 0 && count_primes(3) == 1 && count_primes(1000) == 168);
    assert(gcd(48, 36) == 12 && gcd(7, 0) == 7 && gcd(0, 7) == 7 && gcd(17, 5) == 1);
    return 0;
}
