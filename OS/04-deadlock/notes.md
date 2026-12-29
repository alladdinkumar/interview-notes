---
title: Deadlock
priority: 1
jd: OS / kernel internals
---
## Keywords to say
four conditions: mutual exclusion, hold and wait, no preemption, circular wait · same order for locks · try with timeout · wait-for graph, cycle · livelock, starvation · thread dump · database: victim, retry · dining philosophers · lockdep

## 30-second answer
In a deadlock, threads wait for each other in a circle and none can go on. It needs **four conditions at once**: a resource only one can use, holding while waiting, no taking away, and a circular wait. It is enough to prevent **one**. The usual way is a **fixed order** in which all locks are taken, so there can be no circle. Alternatives are taking all at once or giving up after a timeout. In production I recognise it by a **thread dump**: no CPU, and two threads each waiting for the lock of the other.

## Learn
### Find the circle, avoid the circle
{{code: deadlock.py#graph}}

{{code: deadlock.py#order}}

### Four conditions and how to break them
| Condition | Break it by |
|---|---|
| Mutual exclusion | read-only data, copies, atomic operations |
| Hold and wait | take all locks at once (`std::scoped_lock`) |
| No preemption | `try_lock` with timeout, give back, repeat |
| Circular wait | fixed order for all locks |

## Interview questions
### What are the four conditions, and how do you prevent a deadlock?
The table above. Add what you really do: fixed order, few locks, no calls to foreign code while holding a lock.

### What are livelock and starvation?
Livelock: both react to each other and do not progress, like two people in a corridor who both step aside to the same side. Random waiting helps. Starvation: one never gets its turn, while others do.

### How would you debug a deadlock in production?
Service does not answer, CPU idle. Take several thread dumps: `jstack`, `py-spy dump`, `gdb -p PID` with `thread apply all bt`. Look for threads that stay at the same lock, write down who holds what, find the circle. Save the dump, **then** restart.

### How do you test for deadlocks?
Stress with opposite order of operations (transfer A to B and B to A at the same time), a time limit on every test, ThreadSanitizer, which warns of a wrong lock order even if nothing hangs, `lockdep` in the Linux kernel, Driver Verifier in Windows.

### How do databases handle deadlocks?
They look for circles, end one transaction as the victim, and the application repeats it. Prevent: change rows in the same order, short transactions, suitable indexes, so that fewer rows are locked.

### Explain the dining philosophers.
Five people, five forks, each needs two. If all take the left one first, all wait. Solutions: one takes the right one first (order), at most four at the table (semaphore), or both at once.

### Can one thread deadlock itself?
Yes, if it takes a normal mutex twice, for example through a function that calls another with the same lock. A recursive mutex allows it but often hides poor structure.

### Can a deadlock happen without locks?
Yes: two services that call each other synchronously with full thread pools, two processes that write into full pipes, an `async` program that waits synchronously for its own loop.

### What is the banker's algorithm?
Avoidance: each process says in advance how much it needs **at most**. A request is granted only if the system stays in a **safe state**, meaning there is an order in which all can finish. Example: 10 units, 7 lent, 3 free. If one process needs at most 3 more, it can finish and return its units, then the next: safe. In real systems it is rarely used, as nobody knows the maximum in advance. Systems use a lock order and time limits instead.

### Deadlock detection or prevention?
Prevention for own code, as it is simple with a rule. Detection where the order cannot be known, as in databases.

### What does a watchdog do?
It expects a regular sign of life and otherwise saves a dump and restarts. It limits the damage but does not replace the repair.

## Traps
- Naming only "circular wait".
- Timeouts without giving back the first lock.
- "We have never seen it" says little: it can depend on load and timing.

## Lead angle
Ask in design reviews for the order of the locks, in writing. If nobody can name it, there is none, and a stress test with opposite operations is worth more than any other test for this component.
