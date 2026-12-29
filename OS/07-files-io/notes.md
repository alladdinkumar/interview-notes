---
title: File systems and I/O
priority: 2
jd: OS / kernel internals, Linux / Unix
---
## Keywords to say
inode, directory entry, block · page cache, dirty page, write-back · `fsync` · journal · blocking, non-blocking, multiplexed, asynchronous · select, poll, epoll, io_uring · level or edge triggered · zero copy, `sendfile` · DMA, interrupt, polling · RAID 0, 1, 5, 6, 10 · atomic replace by rename

## 30-second answer
Reading and writing normally go through the **page cache**: `write` returns when the data is in RAM, and only **`fsync`** makes sure that it is on the disk. A **journal** keeps the file system consistent after a crash, but not automatically my data. For many connections one thread each is expensive. With **epoll** one thread asks the kernel which of thousands of sockets are ready, and that is the basis of nginx, Redis and Node.js. **io_uring** goes further: requests and results are exchanged by shared queues with few system calls.

## Learn
### One thread, many connections
{{code: events.py#loop}}

### Save a file safely
{{code: events.py#save}}

### Four models
| Model | The thread | Example |
|---|---|---|
| Blocking | waits | simple tools, one thread per request |
| Non-blocking | gets "not ready" at once | with a loop only |
| Multiplexed | waits for many at once | epoll, kqueue |
| Asynchronous | is informed when **finished** | io_uring, Windows IOCP |

## Interview questions
### Compare select, poll and epoll.
select: at most 1,024 descriptors, all are passed and checked each time. poll: no limit, but still all each time. epoll: the kernel keeps the list and returns only the **ready** ones, so the cost does not grow with the silent connections.

### Level triggered or edge triggered?
Level: reports as long as data is there. Edge: reports only the change, so one must read until `EAGAIN`, otherwise data is left lying.

### What happens at `read()` from a file?
System call, look in the page cache: there, copy, done. Not there: request to the disk, the thread sleeps, DMA brings the data into memory, interrupt, the thread continues.

### What does a journal do?
Changes are first written to a log, then to their place. After a crash the log is repeated. ext4 by default protects only the metadata and the order.

### How do you replace a file without risk?
Write a new file next to it, `fsync`, `rename` over the old one. `rename` is atomic: readers see either the old or the new one. Then `fsync` the folder.

### Which RAID level for what?
0: fast, no protection. 1: mirror. 5: one disk may fail, slow small writes. 6: two may fail. 10: mirror and stripes, good for databases. RAID is **no backup**.

### Interrupt or polling?
Interrupt: the device reports, good with little load. With very much load the interrupts themselves are the load, so Linux switches to polling for network cards (NAPI). DPDK polls all the time and goes past the kernel.

### What is zero copy?
`sendfile` sends from the page cache directly to the card, without the way through the program. Kafka and web servers use it.

### How do you test data safety?
Write with known content, cut the power or reset the virtual machine **hard** in the middle, start again and check: everything confirmed must be there. `kill -9` is not enough, as the page cache survives the death of the process.

### What is direct I/O?
Past the page cache (`O_DIRECT`), used by databases with their own cache and by disk benchmarks.

### What is a filter driver?
In Windows a **minifilter** sits in the file system stack and sees each access: virus scanners, encryption, backup. The filter manager arranges the order by altitude. To test: order with other filters, performance per operation, load and unload under traffic.

## Traps
- "Saved" after `write` or `close`.
- Second run is ten times faster: page cache.
- Blocking file access inside an event loop: all connections wait.

## Lead angle
For each product that stores data I ask for one test: power failure during writing. It is rarely in the plan, and its results are often the most interesting of the release.
