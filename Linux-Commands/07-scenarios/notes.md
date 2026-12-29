---
title: Scenarios: what do you do when …
priority: 1
jd: Linux / Unix, Performance / load testing, Monitoring / observability
---
## Keywords to say
ask first: since when, what changed, who is affected · evidence before restart · narrow down by halves · one hypothesis, one test · stop the damage, then the cause · timeline · prevention

## 30-second answer
For each scenario I use the same frame. **Ask**: what exactly, since when, for whom, what has changed? **Look** at the overall picture before details. **Form a hypothesis and test it** with one command that could prove it wrong. **Reduce the damage** first if customers are affected, but save evidence before. At the end I name the **cause, the repair and the prevention**. The interviewer is mostly interested in the order of my thinking, so I say each step aloud.

## Learn
### The frame in one picture
| Step | Sentence for the interview |
|---|---|
| Clarify | "Is it slow for everyone or for one user? Since when?" |
| Overview | "I start with load, memory, disk, errors, last deployment." |
| Hypothesis | "I suspect the disk. If I am right, `iostat` shows long waits." |
| Result | "It does not. So not the disk. Next: locks." |
| Repair | "First roll back, then search for the cause in peace." |
| Prevention | "An alert at 80 per cent, and a test for this case." |

## Interview questions
### The disk is full. What do you do?
`df -h` which file system, `df -i` inodes, `du -xh / --max-depth=1 | sort -h` where. If `du` shows much less than `df`: a deleted file is still open, `lsof +L1`, restart that program. Quick help: empty a large log with `truncate -s 0`, do not delete it. Then: log rotation and an alert.

### SSH to a server takes 30 seconds, after that everything is fast. Why?
Typically name resolution: the server looks up the client's address (`UseDNS`), or a dead DNS server is first in the list. Or GSSAPI login. `ssh -vvv` shows where it waits.

### The application is slow, but all resources are idle. Why?
It is waiting: lock, full connection pool, slow third party, limit in the container. Take three thread dumps ten seconds apart and look for the same place. Traces show the slow call.

### A process disappears without a message. Why?
OOM killer: `dmesg -T | grep -i oom`, or in the container exit code 137. Otherwise: crash with a core dump (`coredumpctl`), someone stopped it, or a limit.

### "Too many open files". What now?
`ls /proc/PID/fd | wc -l` against `/proc/PID/limits`. Does the number grow without end? A leak, for example connections that are not closed. Is it stable and just high? Raise the limit in the unit file.

### The load is 80 on 8 cores. Is the server overloaded?
Find out what is counted. Many R: too little CPU. Many D: storage. Is the service still answering in time? Then it is a risk but not yet a failure.

### A command says "Permission denied", although I am the owner. Why?
Right `x` missing on the file or on a **parent folder**, file system mounted with `noexec` or read-only, SELinux or AppArmor, immutable flag (`lsattr`), wrong interpreter line.

### Yesterday the test took 10 minutes, today 40. How do you proceed?
What is different: version, data, machine, load from others? Compare the steps: which one became slower? Repeat yesterday's version on today's machine. This separates code from environment in one step.

### The clock on one server is wrong. What breaks?
TLS certificates, tokens, log order, TOTP codes, distributed databases, cron. `timedatectl`, `chronyc tracking`.

### You deleted a file that a running program has open. Can you save it?
Yes, as long as the program runs: `cp /proc/PID/fd/N rescued`.

### You have a hundred servers and one behaves differently. How do you find the difference?
Compare systematically: package list, `sysctl -a`, kernel, firmware, configuration, with `diff` against a healthy one. Then the hardware: disk errors, memory errors, frequency.

### After a deployment the p99 is twice as high, the average is the same. Where do you look?
A small share of requests has become slow: new lock, garbage collection, cold cache, one bad instance, one slow shard. Split the latency by instance, path and customer. The average hides it.

### The server cannot be reached at all. What now?
Console through the cloud provider or the management controller. Is it running? Network, firewall, full disk, kernel panic on the screen? Compare with the last change.

### How do you copy 1 TB to another server with little time?
`rsync` in advance while the system is running, then a short stop and a second `rsync` for the differences. Check with checksums. For many small files `tar | ssh` is faster than single copies.

## Traps
- Naming ten possible causes without an order.
- Rebooting as the first answer.
- Not asking what has changed.

## Lead angle
Prepare two of your **own** cases in this frame, with numbers and with what changed afterwards. One in which your first hypothesis was wrong makes the story credible.
