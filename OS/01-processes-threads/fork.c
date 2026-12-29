// check: linux
#include <assert.h>
#include <pthread.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

// @@ fork
int counter = 0;

void *add(void *unused) { (void)unused; counter += 10; return NULL; }

int main(void) {
    pthread_t t;
    pthread_create(&t, NULL, add, NULL);
    pthread_join(t, NULL);
    assert(counter == 10);                  // a thread changes OUR variable

    int fd[2];
    assert(pipe(fd) == 0);                  // a way between two processes
    pid_t child = fork();
    if (child == 0) {                       // from here on there are two processes
        counter += 100;                     // changes only the copy
        ssize_t sent = write(fd[1], &counter, sizeof counter);
        _exit(sent == sizeof counter ? 7 : 1);
    }
    int from_child = 0, status = 0;
    assert(read(fd[0], &from_child, sizeof from_child) == sizeof from_child);
    waitpid(child, &status, 0);             // collect the result, otherwise it stays a zombie
    assert(from_child == 110);
    assert(counter == 10);                  // our memory is untouched
    assert(WEXITSTATUS(status) == 7);
    puts("ok");
    return 0;
}
// @@ end
