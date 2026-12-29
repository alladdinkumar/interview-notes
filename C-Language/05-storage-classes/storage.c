#include <assert.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>

// @@ static
extern int limit;                                           // declaration: memory is somewhere else
static int hidden = 1;                                      // other files cannot see this name

int next_id(void) {
    static int id = 100;                                    // set once, keeps its value
    return id++;
}
const char *bad_name(int n) {                               // static buffer as the result: a trap
    static char buffer[16];
    snprintf(buffer, sizeof buffer, "test%d", n);
    return buffer;
}
// @@ end
int limit = 5;                                              // the one definition

// @@ volatile
volatile sig_atomic_t stop;                                 // changed by the handler
static void on_signal(int number) { (void)number; stop = 1; }   // only set a flag, nothing else

#define REG32(address) (*(volatile uint32_t *)(address))    // each access really happens
enum { READY = 1u << 0, ERROR = 1u << 3 };

int wait_ready(uintptr_t status, int tries) {               // with a limit: hardware can fail
    while (tries-- > 0) {
        uint32_t s = REG32(status);                         // read once, then check this value
        if (s & ERROR) return -1;
        if (s & READY) return 0;
    }
    return -2;
}
// @@ end

int main(void) {
    assert(next_id() == 100 && limit + hidden == 6);
    assert(next_id() == 101);
    const char *a = bad_name(1), *b = bad_name(2);
    assert(a == b && a[4] == '2');                          // the first result was overwritten

    signal(SIGINT, on_signal);
    assert(!stop);
    raise(SIGINT);
    assert(stop);

    uint32_t fake = 0;                                      // memory instead of a device: testable
    assert(wait_ready((uintptr_t)&fake, 10) == -2);
    fake = READY;
    assert(wait_ready((uintptr_t)&fake, 10) == 0);
    fake = READY | ERROR;
    assert(wait_ready((uintptr_t)&fake, 10) == -1);

    static int zero;                                        // static and global start at 0, local does not
    assert(zero == 0);
    puts("ok");
    return 0;
}
