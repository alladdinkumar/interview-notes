---
title: Packet analysis with Wireshark
priority: 2
jd: Networking / TCP-IP, Defect management / RCA
---
## Keywords to say
capture filter (BPF) or display filter · follow stream · retransmission, duplicate ACK, zero window, RST · delta time · client side and server side at once · expert information · `SSLKEYLOGFILE` · `tshark` for scripts · checksum offload is no error · personal data

## 30-second answer
Packets show what **really** happened, independent of logs. I capture as close as possible to the problem, best on **both sides at once**, with a narrow filter. In Wireshark I filter one connection, look at the handshake, then at the **times between request and answer**. So I see who is waiting: if the ACK comes at once and the answer after two seconds, the server is slow. If the packet is repeated, the network loses it. If the window is zero, the receiver does not read. For TLS I use a key log file in the test environment.

## Learn
### Filters to know
| Aim | Display filter |
|---|---|
| One connection | `tcp.stream eq 5` |
| Address and port | `ip.addr == 10.1.2.3 && tcp.port == 443` |
| New connections | `tcp.flags.syn == 1 && tcp.flags.ack == 0` |
| Problems | `tcp.analysis.flags` |
| Repeats | `tcp.analysis.retransmission` |
| Resets | `tcp.flags.reset == 1` |
| Slow HTTP answers | `http.time > 1` |
| Name of a TLS server | `tls.handshake.extensions_server_name contains "shop"` |
| DNS errors | `dns.flags.rcode != 0` |

Capture filters have other rules (BPF): `host 10.1.2.3 and port 443`.

### Read a pattern
| Seen | Meaning |
|---|---|
| SYN, SYN, SYN without answer | firewall drops, or address is wrong |
| SYN, then RST | nobody listens |
| ACK at once, data after 2 s | server is thinking |
| Data repeated after 200 ms and more | loss |
| `Zero window` from the client | client does not read fast enough |
| RST after exactly 60 s of silence | idle timeout of a device in between |

### Find repeats yourself
A capture file has a simple structure. This program writes one, reads it and finds the repeated segment and the slow answer.

{{code: pcap.py#pcap}}

{{code: pcap.py#analyse}}

## Interview questions
### Capture filter or display filter?
The capture filter decides what is **recorded**: lost is lost, but it saves space. The display filter only decides what is shown.

### How do you prove whether the network or the server is slow?
Compare round-trip time (SYN to SYN-ACK) with the time until the first data byte. If the first is 5 ms and the second 2 s, it is the server. To be sure, capture on the server too.

### How do you capture on a server without Wireshark?
`tcpdump -ni any 'port 443 and host 10.1.2.3' -s 0 -w /tmp/x.pcap -C 100 -W 5`: at most five files of 100 MB. Then copy and open.

### How do you analyse encrypted traffic?
In the test environment with `SSLKEYLOGFILE`, which browsers and curl write. Or before the TLS termination. Without keys, times, sizes, server name and errors in the handshake can still be seen.

### Wireshark shows many "bad checksum". A problem?
Usually not on the sending machine: the network card calculates it later (offload). The same is the reason for segments larger than the MTU.

### How do you find a rare error?
Ring buffer with `-C` and `-W`, plus a trigger: a script stops the capture as soon as the error appears in the log. Synchronise the clocks beforehand.

### What does tshark add?
Automatic checks: `tshark -r x.pcap -Y tcp.analysis.retransmission | wc -l` as an assertion after a test run.

### What do you do in the case of duplicate ACKs?
A few are normal with changed order. Three start a fast repeat. Many together with repeats: loss. Compare both sides in order to see where the packet disappears.

### Are captures a data protection problem?
Yes. They contain addresses, cookies, contents. Capture only what is necessary, store encrypted, delete by a date, do not attach to public tickets.

## Traps
- A capture on only one side cannot show **where** something is lost.
- Blaming the network because of a single repeat.
- Capturing on the wrong interface: use `any` or check with `ip r get`.

## Lead angle
A capture attached to a ticket with one sentence, "packet 41: request, packet 57: answer after 2.1 s, no loss", ends the discussion between network and application team. Teach it to every tester in the team, an hour is enough.
