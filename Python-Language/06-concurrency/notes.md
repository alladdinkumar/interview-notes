---
title: Threads, processes and asyncio
priority: 1
jd: Python, Performance / load testing
---
## Keywords to say
GIL: one thread runs bytecode at a time · I/O-bound or CPU-bound · threads, processes, asyncio · event loop · `await` gives control back · never block the loop · race condition · lock · semaphore to limit · free-threaded build · thread pool

## 30-second answer
The **GIL** lets only one thread execute Python bytecode at a time. It is released while waiting for I/O, so **threads help for I/O** and not for calculations. For CPU work I use **processes**, or libraries that work outside the GIL. **asyncio** runs thousands of waiting tasks in one thread, but only if nothing blocks the event loop. Since 3.14 the build **without the GIL** is officially supported as an option, but it is not the default, and extensions have to be ready for it.

## Learn
### Which one?
| Work | Tool | Why |
|---|---|---|
| Few to hundreds of blocking calls | `ThreadPoolExecutor` | works with normal libraries |
| Thousands of connections | `asyncio` | a task costs kilobytes, not a thread |
| Calculations | `ProcessPoolExecutor` | each process has its own GIL |
| Numeric arrays | NumPy | releases the GIL inside |

### Measured on the same task
{{code: concurrency.py#compare}}

### asyncio with a limit
Without a limit 10,000 tasks open 10,000 connections and the test hits its own machine first.

{{code: concurrency.py#limited}}

### A race condition
`count += 1` is **read, add, write**. Between these steps another thread can run, so updates get lost, even with the GIL.

{{code: concurrency.py#race}}

## Interview questions
### What is the GIL, and why does it exist?
A lock in CPython around the interpreter. It makes reference counting and C extensions simple and single-threaded code fast. The cost: threads do not use several cores for Python code.

### Is the GIL gone now?
Optional. 3.13 brought an experimental build without it, and 3.14 supports the **free-threaded** build officially. The normal build still has the GIL. Without it, single-threaded code is somewhat slower and hidden race conditions show up more often.

### Thread, process or coroutine?
A process has its own memory and is expensive to start. Threads share the memory of a process and are switched by the system at any time. Coroutines share one thread and switch only at `await`.

### Does the GIL make my code thread-safe?
No. Single operations such as `list.append` are atomic in practice, but "check, then change" is not. Use a `Lock`, or hand data over with `queue.Queue`.

### What happens if you call a blocking function inside an async function?
The whole event loop stops: no other task runs, and all latencies rise. Use an async library, or `await asyncio.to_thread(func)`. Debug mode reports calls that take longer than 100 ms.

### How would you make 10,000 HTTP calls quickly?
asyncio with an async HTTP client, one shared session with a connection pool, a **semaphore** of about 100, timeouts, and retries with jitter. Collect errors rather than stop at the first one. And ask whether the target is allowed to receive this load.

### `gather` or `TaskGroup`?
`TaskGroup` (3.11) cancels the other tasks when one fails and waits for all of them. `gather` lets the others continue unless you handle it. `gather(return_exceptions=True)` is useful when you want all results, including errors.

### What does `if __name__ == "__main__"` have to do with multiprocessing?
With the start method "spawn", the child imports your file again. Without the guard it would start children itself. Spawn is the default on Windows and macOS, and on Linux 3.14 changed from "fork" to "forkserver".

### Why is "fork" dangerous in a program with threads?
Only the calling thread exists in the child. A lock held by another thread stays locked forever.

### How do you find a deadlock in Python?
`faulthandler.dump_traceback_later(60)` prints all stacks after 60 seconds, or `py-spy dump --pid` from outside. In tests set `faulthandler_timeout` in pytest. Prevent it with one fixed order for locks, and with timeouts.

### Why does Locust manage many users in one process?
It uses greenlets, which switch while waiting for I/O. But one process still uses one core, so for high load start several workers.

## Traps
- `async def` alone makes nothing faster. Without `await` on real I/O it is only slower.
- Forgetting to `await`: the coroutine never runs, only a warning appears.
- Calling `asyncio.run` inside a running loop.
- Sending large objects between processes: pickling can cost more than the calculation.
- Sharing one browser driver between threads.

## Lead angle
When a load generator "finds" a slow server, first check the **generator**: one Python process at 100% CPU measures itself. I look at its CPU and event loop delay before I open a performance defect.
