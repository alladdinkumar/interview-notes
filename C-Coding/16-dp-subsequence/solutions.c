#include <assert.h>
#include <stdlib.h>
#include <string.h>

static int max(int a, int b) { return a > b ? a : b; }
static int min(int a, int b) { return a < b ? a : b; }

// @@ lcs
int longest_common_subsequence(const char *a, const char *b) {
    int n = (int)strlen(b), *row = calloc(n + 1, sizeof *row);
    if (!row) return -1;
    for (; *a; a++) {
        int diagonal = 0;                                 /* the cell above and to the left */
        for (int j = 1; j <= n; j++) {
            int above = row[j];
            row[j] = *a == b[j - 1] ? diagonal + 1 : max(above, row[j - 1]);
            diagonal = above;
        }
    }
    int answer = row[n];
    free(row);
    return answer;
}

// @@ edit-distance
int edit_distance(const char *a, const char *b) {
    int n = (int)strlen(b), *row = malloc((n + 1) * sizeof *row);
    if (!row) return -1;
    for (int j = 0; j <= n; j++) row[j] = j;              /* from the empty text: only inserts */
    for (; *a; a++) {
        int diagonal = row[0]++;                          /* to the empty text: only deletes */
        for (int j = 1; j <= n; j++) {
            int above = row[j];
            row[j] = *a == b[j - 1] ? diagonal : 1 + min(diagonal, min(above, row[j - 1]));
            diagonal = above;
        }
    }
    int answer = row[n];
    free(row);
    return answer;
}

// @@ lis
int longest_increasing(const int *a, int n) {
    int *tails = malloc((n ? n : 1) * sizeof *tails);     /* tails[k]: smallest end of length k + 1 */
    int length = 0;
    if (!tails) return -1;
    for (int i = 0; i < n; i++) {
        int left = 0, right = length;
        while (left < right) {                            /* first tail that is not smaller */
            int mid = left + (right - left) / 2;
            if (tails[mid] >= a[i]) right = mid; else left = mid + 1;
        }
        tails[left] = a[i];
        if (left == length) length++;
    }
    free(tails);
    return length;
}

// @@ palindrome
/* Returns the length, and *start receives the place where it begins. */
int longest_palindrome(const char *s, int *start) {
    int n = (int)strlen(s), best = 0;
    *start = 0;
    for (int center = 0; center < n; center++) {
        for (int even = 0; even <= 1; even++) {
            int left = center, right = center + even;
            while (left >= 0 && right < n && s[left] == s[right]) { left--; right++; }
            if (right - left - 1 > best) {
                best = right - left - 1;
                *start = left + 1;
            }
        }
    }
    return best;
}
// @@ end

int main(void) {
    int start;
    assert(longest_common_subsequence("abcde", "ace") == 3 && longest_common_subsequence("abc", "def") == 0 && longest_common_subsequence("", "a") == 0);
    assert(edit_distance("horse", "ros") == 3 && edit_distance("intention", "execution") == 5 && edit_distance("", "abc") == 3 && edit_distance("abc", "") == 3);
    assert(longest_increasing((int[]){10, 9, 2, 5, 3, 7, 101, 18}, 8) == 4 && longest_increasing((int[]){7, 7, 7}, 3) == 1 && longest_increasing(NULL, 0) == 0);
    assert(longest_palindrome("babad", &start) == 3 && start == 0 && longest_palindrome("cbbd", &start) == 2 && start == 1 && longest_palindrome("", &start) == 0);
    return 0;
}
