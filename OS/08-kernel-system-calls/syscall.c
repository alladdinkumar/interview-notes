// check: linux
#define _GNU_SOURCE
#include <assert.h>
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

// @@ syscall
#if defined(__x86_64__)
long raw_write(int fd, const char *text, size_t n) {
    long result;
    __asm__ volatile("syscall"                              // change to kernel mode
                     : "=a"(result)
                     : "a"(SYS_write), "D"(fd), "S"(text), "d"(n)   // number and arguments in registers
                     : "rcx", "r11", "memory");
    return result;                                          // negative = error number
}
#else
long raw_write(int fd, const char *text, size_t n) {        // other processors: through the library
    long result = syscall(SYS_write, fd, text, n);
    return result < 0 ? -errno : result;
}
#endif
// @@ end

static volatile sig_atomic_t got = 0;
static void on_signal(int number) { got = number; }         // only simple things are allowed in here

static double ns_per_call(int kernel) {
    struct timespec a, b;
    enum { N = 200000 };
    clock_gettime(CLOCK_MONOTONIC, &a);
    for (volatile int i = 0; i < N; ++i)
        if (kernel) syscall(SYS_getppid);
    clock_gettime(CLOCK_MONOTONIC, &b);
    return ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / N;
}

int main(void) {
    assert(raw_write(1, "hello\n", 6) == 6);
    assert(raw_write(99, "x", 1) == -EBADF);                // no such open file

    struct sigaction action = {.sa_handler = on_signal};
    sigaction(SIGUSR1, &action, NULL);
    kill(getpid(), SIGUSR1);
    assert(got == SIGUSR1);

    printf("empty loop %.1f ns, system call %.1f ns\n", ns_per_call(0), ns_per_call(1));
    return 0;
}
