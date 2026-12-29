---
title: Processes, signals and resources
priority: 1
jd: Linux / Unix, OS / kernel internals, Docker / containers
---
## Keywords to say
PID, parent, fork and exec · states R, S, D, Z, T · SIGTERM asks, SIGKILL forces · exit code 128 + signal · file descriptor · `/proc` · nice · `ulimit` · foreground, background, `nohup` · cgroups limit, namespaces separate · `strace`, `lsof`

## 30-second answer
A process has an ID, a parent, a state and open files, and I can see all of it under **`/proc/PID`**. I stop it with **SIGTERM**, so that it can finish its work, and use **SIGKILL** only if it does not react, because that cannot be caught and leaves things half done. The states tell a lot: **R** is running, **S** waits normally, **D** waits for the disk and cannot be interrupted, **Z** has ended but its parent has not asked for the result. If I don't know what a process is doing, I use `strace -p` and `lsof -p`.

## Learn
### Stop politely or with force
{{code: processes.sh#signals}}

### Look into a process
{{code: processes.sh#proc}}

### Deleted, but the disk is still full
{{code: processes.sh#deleted}}

### Exit codes
| Code | Meaning |
|---|---|
| 0 | success |
| 1 to 125 | error of the program |
| 126, 127 | not executable, not found |
| 130 | ended with Ctrl+C (128 + 2) |
| 137 | SIGKILL (128 + 9), in containers often the memory limit |
| 139 | SIGSEGV (128 + 11), crash |
| 143 | SIGTERM (128 + 15) |

## Interview questions
### What is the difference between SIGTERM and SIGKILL?
SIGTERM (15) can be handled: close connections, finish requests. SIGKILL (9) ends at once in the kernel. Kubernetes sends TERM, waits 30 seconds, then KILL. Test this: no request may fail during a deployment.

### A process uses 100 per cent CPU. How do you find out why?
`top`, then `top -H -p PID` for the thread. `perf top -p PID` or a language tool such as `py-spy` or `jstack` shows the function. If system time is high, `strace -c -p PID` counts the system calls.

### How do you use strace, and what does it show?
All system calls: files, network, waiting. `strace -f -T -e trace=network -p PID` shows the duration of each. It answers "which file is missing?" and "what is it waiting for?". It slows the process down considerably, so be careful in production.

### What is a file descriptor?
A number for something open: file, socket, pipe. 0, 1, 2 are input, output, error. Too many open ones: `Too many open files`. See `ls /proc/PID/fd | wc -l` and `ulimit -n`. A steady increase is a leak.

### What is a zombie?
A process that has ended, while its parent has not collected the exit code. It uses only a table entry. Killing it does not work: repair or end the **parent**.

### What does state D mean?
Uninterruptible sleep, mostly for disk or network storage. Even SIGKILL has to wait. Many D processes raise the load average while the CPU is idle.

### What are cgroups and namespaces?
**Cgroups** limit and count CPU, memory and I/O. **Namespaces** separate the view: processes, network, mounts, users. A container is a normal process with both, not a small virtual machine.

### How do you find which process holds a port or a file?
Port: `ss -ltnp 'sport = :8080'` or `lsof -i :8080`. File: `lsof /path` or `fuser -v /path`.

### How does a program continue after you log out?
`nohup cmd &`, `setsid`, or a session in `tmux`. For anything permanent: a systemd service.

### What do `nice` and `ionice` do?
They change the priority for CPU and disk, from −20 (first) to 19 (last). They help only when there is competition.

### `fork` and `exec`?
`fork` copies the process, `exec` replaces its program. The shell does both for each command. The memory is copied only when written to (copy on write).

## Traps
- `kill -9` as the first step.
- `ps aux | grep name` finds the `grep` itself: use `pgrep -af name`.
- Per cent in `top` refers to one core: 400 % is possible.

## Lead angle
Graceful shutdown is a good test case that few teams have: send SIGTERM under load and count failed requests. The result should be zero.
