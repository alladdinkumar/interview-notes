#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// @@ library
size_t my_strlen(const char *s) {
    const char *p = s;
    while (*p) ++p;
    return (size_t)(p - s);
}
char *my_strcpy(char *to, const char *from) {
    char *start = to;
    while ((*to++ = *from++)) {}                            // copies the zero as well, then stops
    return start;
}
int my_strcmp(const char *a, const char *b) {
    while (*a && *a == *b) { ++a; ++b; }
    return (unsigned char)*a - (unsigned char)*b;
}
void *my_memmove(void *to, const void *from, size_t n) {
    unsigned char *t = to;
    const unsigned char *f = from;
    if (t < f) { while (n--) *t++ = *f++; }                 // target in front: forwards
    else { while (n--) t[n] = f[n]; }                       // target behind: backwards
    return to;
}
// @@ end

// @@ words
static void reverse(char *from, char *to) {                 // to: one behind the last
    while (from < to) { char c = *from; *from++ = *--to; *to = c; }
}
void reverse_words(char *s) {
    reverse(s, s + strlen(s));                              // everything first ...
    while (*s) {                                            // ... then each word back
        size_t n = strcspn(s, " ");
        reverse(s, s + n);
        s += n;
        s += strspn(s, " ");
    }
}
// @@ end

// @@ safe
bool copy(char *to, size_t size, const char *from) {        // false: did not fit
    int n = snprintf(to, size, "%s", from);                 // always writes the zero
    return n >= 0 && (size_t)n < size;                      // n: the length it would have needed
}
bool parse_port(const char *s, int *out) {
    char *end;
    errno = 0;
    long v = strtol(s, &end, 10);
    if (end == s || *end || errno == ERANGE) return false;  // nothing, rest left over, too large
    if (v < 1 || v > 65535) return false;
    *out = (int)v;
    return true;
}
// @@ end

int main(void) {
    char b[20];
    assert(my_strlen("") == 0 && my_strlen("abc") == 3 && strcmp(my_strcpy(b, "lamp"), "lamp") == 0);
    assert(my_strcmp("a", "a") == 0 && my_strcmp("a", "b") < 0 && my_strcmp("ab", "a") > 0);
    char m[] = "abcdef";
    my_memmove(m + 2, m, 4);
    assert(strcmp(m, "ababcd") == 0);
    my_memmove(m, m + 2, 4);
    assert(strcmp(m, "abcdcd") == 0);

    char s[] = "we test every day";
    reverse_words(s);
    assert(strcmp(s, "day every test we") == 0);
    char empty[] = "";
    reverse_words(empty);

    char small[5];
    assert(copy(small, sizeof small, "four") && !copy(small, sizeof small, "fives"));
    assert(strcmp(small, "five") == 0);                     // cut off, but with a zero at the end
    int port = 0;
    assert(parse_port("8080", &port) && port == 8080);
    const char *bad[] = {"", "abc", "80x", "0", "-1", "65536", "99999999999999999999"};
    for (size_t i = 0; i < sizeof bad / sizeof *bad; ++i) assert(!parse_port(bad[i], &port));
    assert(sizeof("abc") == 4 && strlen("abc") == 3);
    puts("ok");
    return 0;
}
