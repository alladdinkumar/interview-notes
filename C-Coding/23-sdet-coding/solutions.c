#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// @@ percentile
static int by_value(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}
int percentile(int *values, int n, int p) {               /* nearest rank; n > 0; sorts values */
    qsort(values, n, sizeof *values, by_value);
    int rank = (int)(((long long)p * n + 99) / 100);      /* rounded up */
    return values[rank - 1];
}

// @@ log-summary
enum { MAX_KEYS = 50, MAX_TIMES = 1000 };
typedef struct { char key[64]; int count, errors, times[MAX_TIMES]; } Summary;

/* 2026-12-29T10:00:01 GET /orders?page=2 200 35ms */
bool parse_line(const char *line, char key[64], int *status, int *ms) {
    char method[8], path[48];
    int end = 0;
    if (sscanf(line, "%*s %7s %47s %d %dms%n", method, path, status, ms, &end) != 4 || !end) return false;
    path[strcspn(path, "?")] = '\0';
    snprintf(key, 64, "%s %s", method, path);
    return true;
}
/* Returns the number of endpoints. *bad counts lines that could not be used. */
int summarise(const char **lines, int n, Summary *out, int *bad) {
    int used = 0;
    *bad = 0;
    for (int i = 0; i < n; i++) {
        char key[64];
        int status, ms, k = 0;
        if (!parse_line(lines[i], key, &status, &ms)) { ++*bad; continue; }
        while (k < used && strcmp(out[k].key, key)) k++;
        if (k == MAX_KEYS || (k < used && out[k].count == MAX_TIMES)) { ++*bad; continue; }
        if (k == used) {
            memset(&out[used], 0, sizeof out[used]);
            strcpy(out[used++].key, key);
        }
        out[k].times[out[k].count++] = ms;
        out[k].errors += status >= 500;
    }
    return used;
}

// @@ retry
typedef enum { DONE, TEMPORARY, BROKEN } Result;

Result retry(Result (*call)(void *), void *context, int attempts, int base_ms, int limit_ms, void (*wait_ms)(int)) {
    for (int n = 0, most = base_ms;; n++) {
        Result r = call(context);
        if (r != TEMPORARY || n + 1 >= attempts) return r;     /* only temporary errors again */
        wait_ms(rand() % (most + 1));                     /* full jitter */
        most = most * 2 < limit_ms ? most * 2 : limit_ms;
    }
}

// @@ rate-limit
typedef struct { double rate, burst, tokens, last; } TokenBucket;

bool allow(TokenBucket *b, double now) {                  /* seconds from a monotonic clock */
    b->tokens += (now - b->last) * b->rate;
    if (b->tokens > b->burst) b->tokens = b->burst;
    b->last = now;
    if (b->tokens < 1) return false;
    b->tokens -= 1;
    return true;
}

// @@ compare-records
typedef struct { int key, value; } Record;
typedef struct { int missing, extra, changed; } Difference;

Difference compare(const Record *expected, int n, const Record *actual, int m) {   /* sorted by key */
    Difference d = {0, 0, 0};
    int i = 0, j = 0;
    while (i < n || j < m) {
        if (j == m || (i < n && expected[i].key < actual[j].key)) {
            d.missing++;
            i++;
        } else if (i == n || actual[j].key < expected[i].key) {
            d.extra++;
            j++;
        } else {
            d.changed += expected[i++].value != actual[j++].value;
        }
    }
    return d;
}
// @@ end

static int calls, waits, longest;
static Result third_time(void *until) { return ++calls < *(int *)until ? TEMPORARY : DONE; }
static Result broken(void *unused) { (void)unused; calls++; return BROKEN; }
static void note_wait(int ms) { waits++; if (ms > longest) longest = ms; }

int main(void) {
    int hundred[100];
    for (int i = 0; i < 100; i++) hundred[i] = 100 - i;
    assert(percentile(hundred, 100, 1) == 1 && percentile(hundred, 100, 95) == 95 && percentile(hundred, 100, 100) == 100 && percentile(hundred, 1, 99) == 1);
    const char *log[] = {"t GET /orders?page=1 200 10ms", "t GET /orders?page=2 503 90ms", "t POST /orders 201 40ms", "", "broken line", "t GET /x 200 fast"};
    static Summary s[MAX_KEYS];
    int bad;
    assert(summarise(log, 6, s, &bad) == 2 && bad == 3);
    assert(!strcmp(s[0].key, "GET /orders") && s[0].count == 2 && s[0].errors == 1 && percentile(s[0].times, 2, 95) == 90);
    int until = 3, never = 99;
    assert(retry(third_time, &until, 4, 200, 5000, note_wait) == DONE && calls == 3 && waits == 2 && longest <= 400);
    calls = 0;
    assert(retry(third_time, &never, 4, 200, 5000, note_wait) == TEMPORARY && calls == 4);
    calls = 0;
    assert(retry(broken, NULL, 4, 200, 5000, note_wait) == BROKEN && calls == 1);
    TokenBucket b = {2, 3, 3, 0};
    assert(allow(&b, 0) && allow(&b, 0) && allow(&b, 0) && !allow(&b, 0) && allow(&b, 0.5) && !allow(&b, 0.5));
    int passed = 0;
    for (int i = 0; i < 10; i++) passed += allow(&b, 100);
    assert(passed == 3);
    Record e[] = {{1, 10}, {2, 20}, {3, 30}}, a[] = {{2, 20}, {3, 99}, {4, 40}};
    Difference d = compare(e, 3, a, 3);
    assert(d.missing == 1 && d.extra == 1 && d.changed == 1);
    return 0;
}
