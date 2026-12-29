#include <assert.h>
#include <stdio.h>
#include <string.h>

// @@ traps
#define BAD_SQUARE(x) x * x                                 // BAD_SQUARE(2 + 3) is 2 + 3 * 2 + 3
#define SQUARE(x) ((x) * (x))
#define BAD_MAX(a, b) ((a) > (b) ? (a) : (b))               // calculates one argument twice
static inline int max(int a, int b) { return a > b ? a : b; }   // better: a function

#define SWAP(type, a, b) do { type t = (a); (a) = (b); (b) = t; } while (0)
// @@ end

// @@ useful
#define COUNT_OF(a) (sizeof(a) / sizeof((a)[0]))            // only for real arrays, not pointers
#define TEXT_(x) #x
#define TEXT(x) TEXT_(x)                                    // two steps, so that x is replaced first
#define VERSION 42

#define CHECK(condition) \
    (++checks, (condition) ? 0 : (++failed, printf("%s:%d: %s\n", __FILE__, __LINE__, #condition)))

#define ERRORS(X) X(NONE) X(TIMEOUT) X(REFUSED)             // X macro: one list, several uses
#define AS_ENUM(name) E_##name,
#define AS_TEXT(name) #name,
enum Error { ERRORS(AS_ENUM) E_COUNT };
static const char *const error_names[] = { ERRORS(AS_TEXT) };       // can never get out of step

#define KIND(x) _Generic((x), int: "int", double: "double", char *: "text", default: "other")
// @@ end

int main(void) {
    int checks = 0, failed = 0;
    assert(BAD_SQUARE(2 + 3) == 11 && SQUARE(2 + 3) == 25);
    int i = 5, m = BAD_MAX(i++, 3);
    assert(m == 6 && i == 7);                               // increased twice!
    i = 5;
    m = max(i++, 3);
    assert(m == 5 && i == 6);

    int a = 1, b = 2;
    if (a < b) SWAP(int, a, b); else a = 9;                 // works without braces
    assert(a == 2 && b == 1);

    assert(COUNT_OF(error_names) == E_COUNT && strcmp(error_names[E_TIMEOUT], "TIMEOUT") == 0);
    assert(strcmp(TEXT(VERSION), "42") == 0 && strcmp(TEXT_(VERSION), "VERSION") == 0);
    CHECK(a == 2);
    CHECK(b == 1);
    assert(checks == 2 && failed == 0);
    assert(strcmp(KIND(1), "int") == 0 && strcmp(KIND(1.0), "double") == 0 && strcmp(KIND(1u), "other") == 0);
    puts("ok");
    return 0;
}
