### In C
- `sscanf` with a width (`%47s`) protects the buffer. `%n` shows how far it read, so you can check that the entire format matched.
- `fgets` reads one line safely. If there is no `'\n'` at the end, the line was longer than the buffer.
- Function pointers pass the call, the sleep function and the clock, so the code can be tested.
- `clock_gettime(CLOCK_MONOTONIC, …)` on Linux, `QueryPerformanceCounter` on Windows.
