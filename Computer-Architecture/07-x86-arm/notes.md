---
title: x86 and ARM
priority: 2
jd: Computer architecture / hardware, C / C++
---
## Keywords to say
instruction set, ABI · CISC, RISC · strong or weak memory order · `char` signed or unsigned · page size 4, 16, 64 KB · SSE/AVX, NEON/SVE · big.LITTLE · emulation (QEMU, Rosetta, Prism) · multi-arch image · cross compile · vCPU: thread or core · price for performance

## 30-second answer
Both are 64-bit architectures with the same byte order, and most code only needs to be compiled again. The differences that cause trouble: ARM has a **weaker memory order**, `char` is **unsigned** on ARM Linux, some systems use **larger pages**, and vector instructions differ. For a port I check first whether all libraries and tools exist for ARM, then run the regression on **real hardware**, with emphasis on parallel code and performance. In the cloud ARM is often cheaper for the same work, but what counts is measured cost per request and not the price per hour.

## Learn
### What differs, seen by a program
{{code: layout.c#layout}}

### Comparison
| | x86-64 | ARM64 |
|---|---|---|
| Length of instructions | 1 to 15 bytes | always 4 bytes |
| General registers | 16 (32 with APX) | 31 |
| Memory order | strong (TSO) | weak |
| `char` on Linux | signed | unsigned |
| Pages | 4 KB | 4, 16 or 64 KB |
| Vectors | SSE, AVX2, AVX-512 | NEON, SVE |
| System call | `syscall` | `svc #0` |
| 1 vCPU in the cloud | usually one hyper-thread | usually a full core |
| Boot | UEFI, ACPI | UEFI with ACPI, or device tree |

### Plan for a port
1. List of all dependencies: packages, agents, drivers, container base images.
2. Build for both in the pipeline: `docker buildx build --platform linux/amd64,linux/arm64`.
3. Unit tests on both, on real machines.
4. Search for risks: `char`, inline assembler, `PAGE_SIZE 4096`, own lock-free code, intrinsics.
5. Performance and cost per unit of work.
6. Release in steps, with a small share of the traffic first.

## Interview questions
### What are the main differences between x86-64 and ARM64?
Memory model, length of instructions, registers, vectors, `char`, page size. Then what it means for tests: races, buffers aligned to pages, performance.

### What is an ABI?
The agreement at the binary level: which registers carry arguments, how structures lie in memory, how system calls work. Same source, other ABI: compile again.

### What does endianness mean?
The order of bytes in a number. x86 and ARM in practice: smallest first (little endian). Networks: largest first. So use `htonl` and `ntohl` or fixed formats.

### Is emulation enough for tests?
For function yes, with patience. Not for performance, not for memory order, not for drivers.

### How do you compare the performance of two architectures fairly?
Same workload, same data, good compiler options for each (`-march`), same number of **real cores** or state otherwise, sustained load instead of a short peak. Result as throughput per price and per watt at the same p99.

### Which errors do you expect in a port?
Races that x86 hid. Comparison of `char` with −1. Fixed page size with `mmap`. Assembler and missing libraries. Slightly different floating-point results. Checksums without hardware help.

### Why are floating-point results slightly different?
Fused multiply-add rounds once instead of twice, and libraries use other algorithms. Tests must compare with a tolerance.

### What is big.LITTLE?
Fast and economical cores in one chip. A benchmark varies depending on where it runs. So bind it to a kind of core and state which.

### What matters for testing the kernel on ARM?
Device tree or ACPI, interrupt controller (GIC), page sizes, boot methods, variety of boards. On x86 the platform is much more uniform.

### What is RISC-V?
An open instruction set without licence fees, with extensions as modules. Common in small controllers, growing in other areas. For testers: check which extensions a chip really has.

## Traps
- "ARM is slower" or "ARM is cheaper" without measuring.
- An image without a platform: runs by emulation, very slowly and unnoticed.
- Testing only on an Apple computer and releasing for ARM servers.

## Lead angle
For such a change I set **exit criteria** at the beginning: all tests green on both, p99 not worse than 5 per cent, 72 hours of stress without a race, cost per million requests lower by at least the agreed value. So it remains a decision based on data.
