---
title: Kernel, system calls and drivers
priority: 2
jd: OS / kernel internals, C / C++, Linux / Unix
---
## Keywords to say
user mode, kernel mode, rings 3 and 0 · system call, trap · interrupt, top half, bottom half · module, driver, probe · oops, panic, kdump · monolithic, hybrid, micro · eBPF · Windows: IRQL, DPC, minifilter, ETW, Driver Verifier, bugcheck, WinDbg · signals

## 30-second answer
The CPU has at least two modes. Programs run in **user mode** and may not touch hardware or foreign memory. The **kernel** may do everything. A **system call** is the controlled way in: the program puts a number and arguments into registers and jumps to a fixed place. That costs about 100 ns and more, so many small calls are expensive. An error in user mode ends one process, but an error in a **driver** ends the whole system. So for kernel code I test with special builds that check memory and locks, on virtual machines with a debugger and a snapshot, and always with load **and** error injection.

## Learn
### A system call without a library
{{code: syscall.c#syscall}}

### Tools for kernel tests
| Purpose | Linux | Windows |
|---|---|---|
| Memory errors | KASAN, kmemleak | Driver Verifier: special pool, pool tracking |
| Locks | lockdep | deadlock detection of Driver Verifier |
| Races | KCSAN | concurrency stress of Driver Verifier |
| Error injection | failslab, fail_make_request | low resources simulation |
| Crash data | kdump, `crash` | memory dump, WinDbg `!analyze -v` |
| Tracing | ftrace, eBPF, perf | ETW, WPR and WPA |
| Fuzzing | syzkaller | IOCTL fuzzers |

## Interview questions
### What runs in kernel mode, and why does a bug in a driver crash the whole system?
Scheduler, memory management, file systems, network stack, drivers. They share **one** address space without protection from each other. A wrong pointer can damage any structure, and so the system stops deliberately before it destroys data.

### System call or library function?
`printf` is a library function that at some point calls `write`. Library calls without a system call are cheap. `strace` shows only the system calls.

### What is an interrupt, and what are top and bottom half?
A signal from the hardware. The top half does only the most urgent and may not sleep. The rest happens later in the bottom half: softirq, tasklet, work queue. In Windows: ISR and DPC.

### What is IRQL?
The interrupt level in Windows. At `PASSIVE_LEVEL` almost everything is allowed. At `DISPATCH_LEVEL` no waiting and no access to pageable memory. Breaking this gives the bugcheck `IRQL_NOT_LESS_OR_EQUAL` or `DRIVER_IRQL_NOT_LESS_OR_EQUAL`.

### How do you read a kernel oops?
What happened (NULL pointer, page fault), at which place (`RIP`), in which process, the call trace from bottom to top, the taint flags (foreign module?), last loaded modules. With symbols `addr2line` or `gdb` gives the line. The **first** oops counts, later ones are often consequences.

### How do you set up kernel debugging?
Virtual machine as the target, debugger on the other computer: by network or serial line. Windows: `bcdedit /debug on`, `kdnet`, WinDbg with symbols. Linux: `kgdb`, or QEMU with `-s` and gdb. Crash dumps switched on for cases without a debugger.

### How do you test a driver?
Install, remove, update, restart, sleep and wake, unplug suddenly, load for hours with Driver Verifier or KASAN, lack of memory, invalid IOCTLs from a normal user, several processors, compatibility with other drivers, performance with and without it.

### What is ETW?
Event Tracing for Windows: **providers** report events, a **controller** starts sessions, **consumers** read them live or from a file. Little overhead, usable in production.

### How do you build and load a kernel module?
`make -C /lib/modules/$(uname -r)/build M=$PWD modules`, `insmod x.ko` or `modprobe x`, `dmesg`, `lsmod`, `rmmod x`. Test loading and unloading a hundred times, for leaks and leftovers.

### What is eBPF?
Small checked programs in the kernel, without a module. The verifier makes sure that they end and touch only allowed memory. For observation, network, security.

### Monolithic kernel or microkernel?
Linux: monolithic with loadable modules, fast, shared address space. Microkernel: drivers as processes, more robust, more messages. Windows and macOS are mixed forms.

## Traps
- Testing drivers only on one processor or only with a quick machine.
- No symbols saved for the released build: the dump from the customer cannot be read.
- Tests on your own work computer rather than in a virtual machine.

## Lead angle
For kernel components I define the exit rule in hours, not in test cases: for example 72 hours of stress with Driver Verifier or KASAN on the supported versions, without a crash and with stable memory. Everything else is a condition to even begin.
