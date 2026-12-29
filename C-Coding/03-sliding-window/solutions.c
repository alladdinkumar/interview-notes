#include <assert.h>
#include <string.h>

// @@ max-average
double max_average(const int *a, int n, int k) {
    long long total = 0;
    for (int i = 0; i < k; i++) total += a[i];
    long long best = total;
    for (int i = k; i < n; i++) {
        total += a[i] - a[i - k];                         /* one in, one out */
        if (total > best) best = total;
    }
    return (double)best / k;
}

// @@ longest-unique
int longest_unique(const char *s) {
    int next[256] = {0}, left = 0, best = 0;              /* next[c]: behind the last c */
    for (int right = 0; s[right]; right++) {
        unsigned char c = (unsigned char)s[right];
        if (next[c] > left) left = next[c];
        next[c] = right + 1;
        if (right - left + 1 > best) best = right - left + 1;
    }
    return best;
}

// @@ replace-letters
int longest_after_replacing(const char *s, int k) {
    int count[256] = {0}, left = 0, highest = 0, right = 0;
    for (; s[right]; right++) {
        int now = ++count[(unsigned char)s[right]];
        if (now > highest) highest = now;
        if (right - left + 1 - highest > k) count[(unsigned char)s[left++]]--;
    }
    return right - left;                                  /* the window never shrinks */
}

// @@ min-window
/* Returns the start of the shortest window, or -1. *length receives its size. */
int min_window(const char *s, const char *t, int *length) {
    int need[256] = {0}, missing = (int)strlen(t), left = 0, start = -1;
    for (const char *p = t; *p; p++) need[(unsigned char)*p]++;
    *length = 0;
    for (int right = 0; s[right]; right++) {
        if (need[(unsigned char)s[right]]-- > 0) missing--;
        while (missing == 0) {
            if (start < 0 || right - left + 1 < *length) {
                start = left;
                *length = right - left + 1;
            }
            if (++need[(unsigned char)s[left++]] > 0) missing++;
        }
    }
    return start;
}
// @@ end

int main(void) {
    int length;
    assert(max_average((int[]){1, 12, -5, -6, 50, 3}, 6, 4) == 12.75);
    assert(longest_unique("abcabcbb") == 3 && longest_unique("abba") == 2 && longest_unique("") == 0);
    assert(longest_after_replacing("AABABBA", 1) == 4 && longest_after_replacing("ABAB", 2) == 4);
    assert(min_window("ADOBECODEBANC", "ABC", &length) == 9 && length == 4);
    assert(min_window("a", "aa", &length) == -1 && length == 0);
    return 0;
}
