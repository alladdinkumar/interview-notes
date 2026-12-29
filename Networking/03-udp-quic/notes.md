---
title: UDP and QUIC
priority: 2
jd: Networking / TCP-IP
---
## Keywords to say
8-byte header, no connection, no guarantee · message borders stay · application decides about repeating · QUIC: UDP + TLS 1.3 + streams · connection ID survives a change of network · 0-RTT, replay · no head-of-line blocking between streams · amplification attack · jitter buffer

## 30-second answer
UDP sends single datagrams: no handshake, no confirmation, no order. That is good if speed matters more than completeness, or if the application has better rules of its own. **QUIC** uses UDP as a base and builds on it what TCP offers, plus encryption: **TLS 1.3 is built in**, connection and encryption are ready in one round trip, and several **streams** are independent, so a lost packet only stops its own stream. The connection has an **ID** instead of being tied to the address, so a change from Wi-Fi to mobile data does not interrupt it. HTTP/3 runs on QUIC.

## Learn
### Reliability on top of UDP
What TCP and QUIC do in principle: number, confirm, repeat, discard duplicates.

{{code: reliable.py#reliable}}

### TCP, UDP, QUIC
| | TCP | UDP | QUIC |
|---|---|---|---|
| Start, with encryption | 2 round trips (TLS 1.3) | none | 1, or 0 when known |
| Order | whole connection | none | per stream |
| Borders of messages | no | yes | no, but many streams |
| Runs in | kernel | kernel | mostly the application |
| Change of address | connection breaks | not relevant | continues |

## Interview questions
### Why is DNS mostly UDP?
One question, one answer: a handshake would cost more than the content. For long answers and zone transfers it changes to TCP. Tests should cover both, as firewalls often forget TCP port 53.

### Is UDP faster than TCP?
There is no start-up and no waiting for repeats, so the first message arrives sooner. For large amounts of data TCP is often just as fast, since cards and kernels are optimised for it.

### What does an application on UDP have to solve itself?
Loss, duplicates, order, speed control, size (below about 1,200 bytes to avoid fragments), and safety against false senders.

### How do you test a video or voice application?
With loss, delay, **jitter** (variation of delay) and changing bandwidth, by `tc netem`. Measure quality: MOS, freezes, time until recovery. One per cent spread out is much more harmless than one per cent in a block.

### What is the advantage of QUIC over TCP + TLS + HTTP/2?
Faster start, no blocking among streams, change of network without interruption, and it can develop faster, because it is not in the kernel.

### And its disadvantages?
Some networks block UDP, so a fallback to TCP is needed. More CPU per byte. Encrypted headers make analysis harder: you need the keys (`SSLKEYLOGFILE`).

### What is the risk of 0-RTT?
Data in the first packet can be recorded and **sent again** by an attacker. So only for requests without effects, such as GET.

### What is an amplification attack?
A small question with a false sender address causes a large answer to the victim. QUIC therefore limits answers to three times the received data until the address is confirmed.

### How do you test the fallback?
Block UDP port 443. The page must load over HTTP/2, without a noticeable pause. Then allow it again and check in the browser which protocol is used.

## Traps
- "UDP is unreliable, so it is bad."
- Testing load on UDP without checking for loss at the **receiver**: the sender always reports success.
- Load balancers must keep QUIC connections together by the ID, not by address.

## Lead angle
Few teams test HTTP/3 although the CDN has long since switched it on. A comparison of both protocols with 2 per cent loss is a small test with a surprising chart for the management.
