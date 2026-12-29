---
title: NUMA, PCIe, accelerators and server hardware
priority: 2
jd: Computer architecture / hardware, Performance / load testing
---
## Keywords to say
socket, node, local and remote memory · first touch · `numactl`, interleave · memory channels, bandwidth · PCIe lanes and generations · DMA, IOMMU, SR-IOV · GPU: throughput, transfer is the bottleneck · BMC, IPMI, Redfish · ECC, MCE, RAS · thermal and power throttling

## 30-second answer
A server with two sockets is **NUMA**: each processor has its own memory, and access to that of the other takes about 1.5 to 2 times as long. Linux puts a page where it is **first written**, so it depends on the thread that initialises the data. For comparable measurements I bind process and memory with `numactl`. On the I/O side I count **PCIe lanes**: a card in a slot with too few lanes is slow without any error message. And I check the health of the hardware through the **BMC**: temperature, power, memory errors, since a throttled machine otherwise looks like bad software.

## Learn
### A server with two sockets
{{diagram: numa}}

### Check before the benchmark
| Question | Command |
|---|---|
| Which nodes, which cores? | `lscpu`, `numactl -H` |
| Bind to node 0 | `numactl --cpunodebind=0 --membind=0 cmd` |
| Remote accesses? | `numastat -p PID` |
| Card on which node? | `cat /sys/class/net/eth0/device/numa_node` |
| Lanes and speed really in use? | `lspci -vv`: compare `LnkSta` with `LnkCap` |
| Memory errors? | `edac-util`, `rasdaemon`, `dmesg` |
| Temperature, power, events | `ipmitool sensor`, `ipmitool sel list`, Redfish |
| Frequency under load | `turbostat` |

### Bandwidth to remember
| Connection | About |
|---|---|
| PCIe 4.0 x4 (NVMe SSD) | 8 GB/s |
| PCIe 4.0 x16 | 32 GB/s |
| PCIe 5.0 x16 | 64 GB/s |
| DDR5-4800, one channel | 38 GB/s |
| 100 Gbit/s network | 12.5 GB/s |

## Interview questions
### What is NUMA, and how does it show in a benchmark?
Differing access times to memory. Signs: results in two groups, depending on where the scheduler puts the process, and bad scaling beyond one socket.

### What does first touch mean?
Memory is assigned at the first write, on the node of the writing thread. If one thread initialises all data, everything lies on one node and the other socket always reads remotely. So initialise in parallel.

### Bind or interleave?
Bind if the work fits on one node. Interleave (`--interleave=all`) for large data used by all, so that no node is overloaded. That is a common recommendation for databases with large caches.

### Which memory configuration is a classic mistake?
Not all channels filled. Then bandwidth is missing, although the amount is right. Measure with STREAM and compare with channels × rate × 8 bytes.

### What are DMA and IOMMU?
DMA: the device writes directly into memory without the CPU. The IOMMU translates and protects the addresses, and it makes passing devices to virtual machines safe.

### What is SR-IOV?
One card presents itself as many virtual ones, which are given directly to virtual machines. Almost full speed, but moving a machine while running becomes harder.

### When is a GPU faster than a CPU?
With the same operation on very much data, such as matrices. Not with many branches, small amounts or frequent transfers. In tests watch utilisation, memory, transfer time, temperature, and errors (Xid, ECC).

### What does a BMC do, and how do IPMI and Redfish differ?
A small computer on the mainboard that works even if the server is off: switch on and off, console, sensors, event log. IPMI is the old binary protocol, **Redfish** the modern one with REST and JSON over HTTPS. For automation Redfish is better to use and to test.

### How do you validate new server hardware?
Inventory against the order, firmware versions, burn-in for CPU, memory, disk and network over 24 to 72 hours, temperature and throttling, error counters before and after, performance against a reference machine, failure of power supply, fan and disk, restart in a loop.

### What are correctable and uncorrectable memory errors?
ECC repairs one flipped bit and counts it. Many corrected errors on one module: replace it in advance. Uncorrectable ones end the process or the machine (machine check).

### Two identical servers differ by 8 per cent. Why?
BIOS profile, power limit, temperature and position in the rack, memory configuration, firmware, microcode, a disk that is ageing. Compare settings automatically before you compare the software.

## Traps
- Results without the BIOS power profile.
- Benchmarking a card in an x16 slot that is wired with only 8 lanes.
- Taking the first of ten new machines as the reference.

## Lead angle
Automate a hardware check that runs **before** each performance run and refuses to start if something differs from the reference. It prevents the most expensive kind of result: a wrong one that looks right.
