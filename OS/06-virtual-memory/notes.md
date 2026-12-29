---
title: Virtual memory and paging
priority: 1
jd: OS / kernel internals, Computer architecture / hardware
---
## Keywords to say
virtual to physical, page of 4 KB · page table, four or five levels · MMU, TLB · minor and major page fault · demand paging, copy on write · isolation · swapping, thrashing · LRU approximated, Belady · huge pages · `mmap` · overcommit · NX bit, ASLR

## 30-second answer
Each process sees its **own address space**. The MMU translates virtual pages to physical ones with the **page table**, and the **TLB** remembers recent translations. So processes are isolated, memory need not be continuous, and pages are loaded only when used. If a page is not there, a **page fault** occurs: minor, if it is already in RAM, major, if it must be read from disk, and that is a thousand times slower. If the active pages no longer fit into RAM, the system spends its time swapping: **thrashing**.

## Learn
### Translate an address, choose a victim
{{code: paging.py#translate}}

{{code: paging.py#replace}}

{{code: paging.py#belady}}

### How far does the TLB reach?
| Page size | 1,536 entries cover |
|---|---|
| 4 KB | 6 MB |
| 2 MB | 3 GB |

That is why databases and virtual machines use huge pages.

## Interview questions
### What is virtual memory, and why do we need it?
Three reasons: **isolation**, **simple view** (every program thinks it has the memory for itself), and **more** than the physical RAM, by loading on demand and swapping.

### How does paging work? What is a page table?
The address is divided into page number and offset. The table gives the frame for the page number, with rights: read, write, execute. With 48 bits there are four levels, so empty areas need no table.

### Paging or segmentation?
Paging: blocks of **fixed** size, invisible to the program, wastes only the end of the last page (internal fragmentation). Segmentation: blocks of **different** size by meaning, such as code, data, stack, and leaves gaps that do not fit (external fragmentation). Today's systems use paging. On 64-bit x86 segmentation is practically switched off.

### What is demand paging?
A page only gets real memory at the **first access**. That is why programs start quickly, and why the first run in a benchmark is slower: it contains the page faults.

### What happens at a page fault?
The CPU jumps into the kernel. Is the address allowed? No: SIGSEGV. Yes: take a free frame, fill it (zeros, from file, from swap, or a copy at copy on write), enter it, and repeat the instruction.

### What is the TLB, and why does it matter for performance?
A small cache for translations. A miss costs up to four memory accesses. Programs that jump around in a lot of memory suffer. Remedy: huge pages, better locality. `perf stat -e dTLB-load-misses`.

### What is a TLB shootdown?
If a mapping changes, every core that runs this process must delete its old translation. The kernel interrupts them for this. With many threads and frequent `mmap` and `munmap` this costs noticeable time: visible as many inter-processor interrupts.

### What is thrashing?
The working sets are larger than RAM, so pages go out that are needed again at once. CPU low, disk busy, everything stands still. Remedy: fewer processes, more RAM, not more CPU.

### What is mmap, and when is it useful?
Maps a file into the address space: reading as from an array, loading page by page, shared among processes. Good for large files with random access and for shared memory. Errors in reading come as a signal (SIGBUS) and not as a return value.

### How does the kernel choose which page goes out?
Approximately least recently used, by an access bit and lists for active and inactive pages. Clean pages from files can just be dropped, changed ones must be written first.

### What is Belady's anomaly?
With FIFO, more frames can lead to **more** faults. LRU does not have it.

### Is swapping always bad?
A little of rarely used pages is fine. Constant `si` and `so` in `vmstat` is bad. For latency-critical services and many Kubernetes nodes swap is switched off or limited.

### How do memory limits of containers fit in?
The cgroup counts anonymous memory and page cache. At the limit, first the cache is reduced, then the OOM killer comes inside the group.

### What are ASLR and NX?
ASLR puts stack, heap and libraries at random addresses. NX forbids executing data. Both make attacks harder.

## Traps
- Confusing "virtual size" with use.
- Counting page faults without distinguishing minor from major.
- Benchmarking the first access: it contains page faults.

## Lead angle
For a memory test choose data larger than RAM **once** on purpose, and describe how the system behaves. "Becomes slower but answers" and "stands still for ten minutes" are two very different products.
