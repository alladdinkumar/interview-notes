#include <assert.h>
#include <ctype.h>
#include <limits.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// @@ palindrome
bool is_palindrome(const char *s) {
    int left = 0, right = (int)strlen(s) - 1;
    while (left < right) {
        unsigned char a = (unsigned char)s[left], b = (unsigned char)s[right];
        if (!isalnum(a)) left++;
        else if (!isalnum(b)) right--;
        else if (tolower(a) != tolower(b)) return false;
        else left++, right--;
    }
    return true;
}

// @@ reverse-words
static void reverse(char *from, char *to) {               /* to points behind the last one */
    while (from < --to) {
        char c = *from;
        *from++ = *to;
        *to = c;
    }
}
void reverse_words(char *s) {
    char *write = s;
    for (const char *read = s; *read; read++)             /* keep one space between words */
        if (*read != ' ' || (write > s && write[-1] != ' ')) *write++ = *read;
    if (write > s && write[-1] == ' ') write--;
    *write = '\0';
    reverse(s, write);                                    /* everything, then each word */
    while (*s) {
        char *end = s + strcspn(s, " ");
        reverse(s, end);
        s = *end ? end + 1 : end;
    }
}

// @@ atoi
int my_atoi(const char *s) {
    int sign = 1;
    long long value = 0;
    while (*s == ' ') s++;
    if (*s == '+' || *s == '-') sign = *s++ == '-' ? -1 : 1;
    for (; *s >= '0' && *s <= '9'; s++) {
        value = value * 10 + (*s - '0');
        if (value > INT_MAX) return sign > 0 ? INT_MAX : INT_MIN;   /* check in every step */
    }
    return (int)(sign * value);
}

// @@ find
/* Index of the first match, -1 for none, -2 when memory is missing. */
int find(const char *text, const char *pattern) {
    int m = (int)strlen(pattern), k = 0;
    if (m == 0) return 0;
    int *fits = calloc(m, sizeof *fits);                  /* longest start that is also an end */
    if (!fits) return -2;
    for (int i = 1; i < m; i++) {
        while (k && pattern[i] != pattern[k]) k = fits[k - 1];
        fits[i] = k += pattern[i] == pattern[k];
    }
    int found = -1;
    k = 0;
    for (int i = 0; text[i] && found < 0; i++) {          /* i never goes back */
        while (k && text[i] != pattern[k]) k = fits[k - 1];
        k += text[i] == pattern[k];
        if (k == m) found = i - m + 1;
    }
    free(fits);
    return found;
}

// @@ compress
int compress(char *chars, int n) {
    int write = 0;
    for (int read = 0; read < n;) {
        int start = read;
        char digits[12];
        while (read < n && chars[read] == chars[start]) read++;
        chars[write++] = chars[start];
        if (read - start > 1) {
            int length = snprintf(digits, sizeof digits, "%d", read - start);
            memcpy(chars + write, digits, length);
            write += length;
        }
    }
    return write;
}
// @@ end

int main(void) {
    assert(is_palindrome("A man, a plan, a canal: Panama") && !is_palindrome("race a car") && is_palindrome(" ") && is_palindrome(""));
    char a[] = "  the sky   is blue ", b[] = "  ", c[] = "abbbbbbbbbbbb";
    reverse_words(a);
    reverse_words(b);
    assert(!strcmp(a, "blue is sky the") && !strcmp(b, ""));
    assert(my_atoi("42") == 42 && my_atoi("   -042") == -42 && my_atoi("4193 with") == 4193 && my_atoi("words 9") == 0 && my_atoi("+-12") == 0);
    assert(my_atoi("-91283472332") == INT_MIN && my_atoi("2147483648") == INT_MAX && my_atoi("-2147483648") == INT_MIN && my_atoi("") == 0);
    const char *texts[] = {"", "a", "aabaabaaf", "abababac", "mississippi"}, *patterns[] = {"", "a", "aabaaf", "ababac", "issip", "zz"};
    for (int i = 0; i < 5; i++)
        for (int j = 0; j < 6; j++) {
            const char *hit = strstr(texts[i], patterns[j]);
            assert(find(texts[i], patterns[j]) == (hit ? (int)(hit - texts[i]) : -1));
        }
    assert(compress(c, 13) == 4 && !memcmp(c, "ab12", 4));
    return 0;
}
