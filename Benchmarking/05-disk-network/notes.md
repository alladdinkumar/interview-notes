---
title: Disk and network benchmarks
priority: 2
jd: Benchmarking and profiling, Networking / TCP-IP, Linux / Unix
---
## Keywords to say
IOPS, throughput, latency · block size, queue depth, read/write mix, random or sequential · `O_DIRECT` avoids the page cache · `fsync` · fio, iperf3 · bandwidth-delay product · Little: concurrency = rate × latency · RTT, loss, jitter · fill the SSD first · percentiles

## 30-second answer
For a disk one number is not enough: I state **block size, random or sequential, read/write share, queue depth**, and then report IOPS, throughput **and latency percentiles**. I use **fio** with direct I/O, so that I test the disk and not the RAM, with a file larger than the memory, and long enough that the SSD's fast cache is full. For networks I measure **RTT, loss and throughput** with ping and iperf3, in both directions and with several streams. More queue depth gives more throughput until the device is full, and after that only more waiting.

## Learn
### fio, explained
```sh
fio --name=db --filename=/data/test --size=20G --direct=1 --ioengine=io_uring \
    --rw=randrw --rwmixread=70 --bs=8k --iodepth=16 --numjobs=4 \
    --time_based --runtime=300 --ramp_time=30 --group_reporting --output-format=json
```
| Option | Why |
|---|---|
| `--direct=1` | past the page cache |
| `--rw=randrw --bs=8k` | like a database |
| `--iodepth=16` | requests on the way at the same time |
| `--ramp_time=30` | warm-up is not counted |
| `--size=20G` | larger than caches |

**Careful:** writing to a device (`--filename=/dev/...`) destroys its data. Use a file.

### iperf3
```sh
iperf3 -s                                  # on the server
iperf3 -c server -t 30 -P 4                # four TCP streams
iperf3 -c server -t 30 -R                  # reverse direction
iperf3 -c server -u -b 500M                # UDP: loss and jitter at 500 Mbit/s
```

### What does "safely written" cost?
{{code: io_bench.py#fsync}}

### One request at a time, or many?
{{code: io_bench.py#pipeline}}

### Orders of magnitude to remember
| Step | About |
|---|---|
| L1 cache | 1 ns |
| Main memory | 100 ns |
| NVMe SSD, random read | 50 to 100 µs |
| Round trip in a data centre | 0.2 to 0.5 ms |
| Hard disk, random read | 5 to 10 ms |
| Round trip India to Europe | 110 to 150 ms |

## Interview questions
### IOPS, throughput, latency: how are they connected?
Throughput = IOPS × block size. And **Little's law**: requests under way = IOPS × latency. With queue depth 32 and 0.1 ms the maximum is 320,000 IOPS.

### Why does fio show much better values than the application?
fio uses many requests at once, the application perhaps one after another with `fsync`. Set fio to the real pattern: record block sizes and depth with `iostat` or `blktrace` first.

### Why must an SSD be prepared?
A new or empty SSD writes into free cells and a fast SLC cache. After a while it must move and erase blocks, and speed falls. So fill it first, then measure in steady state.

### `write` returned. Is the data on the disk?
No, only in the page cache. `fsync` waits for the device. Databases collect several commits into one `fsync` (group commit).

### iperf3 reaches only 300 Mbit/s on a line with 1 Gbit/s. Why?
With long distance: the TCP window is too small. Needed: bandwidth × RTT, so 1 Gbit/s × 100 ms = 12.5 MB. Also loss, one busy CPU core, a limit of the cloud instance, or a wrong duplex setting. Test with several streams and with UDP.

### What is the difference between bandwidth, throughput and goodput?
Bandwidth: what the line can do. Throughput: what is really transferred. Goodput: useful data without headers and repeats.

### How do you simulate a bad network?
`tc qdisc add dev eth0 root netem delay 100ms 20ms loss 1%`, removed with `del`. It affects outgoing packets. With containers, tools such as toxiproxy work too.

### How do you benchmark in the cloud?
Watch burst credits, limits per instance and disk size, and neighbours. Long runs, several instances, different times of the day. State type and region in the report.

### What does `%util` 100 in iostat mean?
At least one request was always under way. For a hard disk that means full. An SSD handles many in parallel, so look at latency and queue as well.

## Traps
- `dd` without `oflag=direct`: measures RAM.
- Average latency only. The p99 decides about a database.
- Client and server on the same machine: no network measured.

## Lead angle
Before the performance tests start, measure the platform itself: disk, network, CPU, on each test system. Half an hour of work. It has more than once shown that the "slow release" was a slow machine.
