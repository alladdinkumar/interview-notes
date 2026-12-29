---
title: Logger
priority: 1
jd: OOP and design patterns, Monitoring / observability
---
## Keywords to say
level, filter before formatting · sink interface: file, console, network · formatter · asynchronous: queue + one writer · bounded queue: wait, drop, count · flush on error and at the end · rotation · structured, JSON · thread-safe · no secrets in the log

## 30-second answer
A logger has three parts: the **level**, which decides whether anything happens, the **format**, and one or more **sinks** as targets behind an interface. For speed it is **asynchronous**: the caller only puts the message into a queue, and one thread writes. The queue is **bounded**, and I must decide what happens when it is full: wait, or discard and count. Errors are written at once, since they are needed after a crash. At the end the logger empties its queue before it closes.

## Learn
### Draw it
{{diagram: logger}}

### The code
{{code: logger.cpp#types}}

{{code: logger.cpp#logger}}

## Interview questions
### Which classes do you define?
`Logger` (entrance, level), `Record` (time, level, thread, text), `Sink` (interface) with `FileSink`, `ConsoleSink`, and `Formatter`. Configuration outside.

### Which patterns appear?
Strategy for format and sink, observer or composite for several sinks, producer and consumer for the queue. In older solutions chain of responsibility for levels, which I would not do.

### How do you make it fast?
Check the level **before** the text is built, otherwise you pay for messages nobody sees. Queue instead of writing directly, write in batches, format in the background thread.

### The queue is full. What now?
Three strategies: **wait** (nothing lost, but the service slows down), **discard** (fast, count and report the number), or discard only DEBUG and INFO. Usually the third.

### What happens to messages when the program crashes?
Those in the queue are lost. So flush at ERROR, and a handler for signals at most writes something simple. For the highest safety: memory-mapped file.

### How does rotation work?
Check size or date before writing, close, rename, open new, delete the oldest. In containers rather write to stdout and leave it to the platform.

### Why structured logs?
JSON fields can be searched and counted: `level=error AND order=17`. Text needs fragile expressions. Always include the trace ID.

### What must never be in the log?
Passwords, tokens, card data, personal data without need. Filter in the formatter, and a test that searches the logs of a test run for known secrets.

### How do you test it?
Sink that collects in memory. Level filter, order per thread, nothing lost at the end (8 threads × 10,000 messages), slow sink with a full queue, sink that throws: the application must not crash. Performance: time per call for the caller at p99, with and without a slow disk.

### One global logger or passed in?
In practice often global by name, since it is needed everywhere. Then it must be replaceable for tests.

## Traps
- `std::endl` in the hot path: writes to the disk every time.
- Joining the thread without emptying the queue.
- Unbounded queue: a slow disk becomes a memory problem.

## Lead angle
Logging is a frequent hidden cause of bad p99 values: a synchronous logger on a slow disk stops all threads. In a performance test always make one comparison with the log level of production.
