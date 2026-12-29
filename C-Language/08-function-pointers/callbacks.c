#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>

// @@ callback
static int ascending(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);                               // x - y could overflow
}
typedef void (*Visit)(int value, void *context);            // context: the callback's own data
void for_each(const int *a, size_t n, Visit visit, void *context) {
    for (size_t i = 0; i < n; ++i) visit(a[i], context);
}
static void add(int value, void *context) { *(long *)context += value; }
// @@ end

// @@ machine
typedef enum { IDLE, RUNNING, PAUSED, STATES } State;
typedef enum { START, PAUSE, STOP, EVENTS } Event;

static const State next[STATES][EVENTS] = {                 // the whole logic at a glance
    [IDLE]    = {[START] = RUNNING, [PAUSE] = IDLE,   [STOP] = IDLE},
    [RUNNING] = {[START] = RUNNING, [PAUSE] = PAUSED, [STOP] = IDLE},
    [PAUSED]  = {[START] = RUNNING, [PAUSE] = PAUSED, [STOP] = IDLE},
};
// @@ end

// @@ seam
typedef struct {                                            // everything that touches the outside
    int (*send)(void *self, const char *text);
    void (*sleep_ms)(void *self, int ms);
    void *self;
} Port;

int retry_delay(int attempt) {                              // 100, 200, 400 ... at most 5000
    return attempt >= 6 ? 5000 : 100 << attempt;
}
int send_with_retry(const Port *port, const char *text, int tries) {
    for (int i = 0; i < tries; ++i) {
        if (port->send(port->self, text) == 0) return i + 1;
        port->sleep_ms(port->self, retry_delay(i));
    }
    return -1;
}

typedef struct { int fail_first, sent, slept; } Fake;       // the test's version: no network, no waiting
static int fake_send(void *self, const char *text) {
    Fake *f = self;
    (void)text;
    return ++f->sent <= f->fail_first ? -1 : 0;
}
static void fake_sleep(void *self, int ms) { ((Fake *)self)->slept += ms; }
// @@ end

int main(void) {
    int a[] = {3, INT_MIN, INT_MAX, -1};
    qsort(a, 4, sizeof *a, ascending);
    assert(a[0] == INT_MIN && a[1] == -1 && a[3] == INT_MAX);
    long sum = 0;
    for_each((int[]){1, 2, 3}, 3, add, &sum);
    assert(sum == 6);

    State s = IDLE;
    const Event events[] = {PAUSE, START, PAUSE, START, STOP};
    const State expected[] = {IDLE, RUNNING, PAUSED, RUNNING, IDLE};
    for (int i = 0; i < 5; ++i) assert((s = next[s][events[i]]) == expected[i]);

    Fake f = {.fail_first = 2};
    Port port = {fake_send, fake_sleep, &f};
    assert(send_with_retry(&port, "hello", 5) == 3 && f.slept == 300);
    f = (Fake){.fail_first = 99};
    assert(send_with_retry(&port, "hello", 3) == -1 && f.sent == 3 && f.slept == 700);
    assert(retry_delay(5) == 3200 && retry_delay(6) == 5000 && retry_delay(63) == 5000);
    puts("ok");
    return 0;
}
