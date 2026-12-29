---
title: Network commands
priority: 1
jd: Linux / Unix, Networking / TCP-IP
---
## Keywords to say
`ip a`, `ip r` · `ss -tulpn` · `ping`, `mtr` · `dig` · `curl -v`, `-w` timings · `nc -zv` · `tcpdump` · `iptables`, `nft` · refused, timed out, reset: three different causes · `ethtool`, `tc netem`

## 30-second answer
I check from the bottom upwards: does the machine have an **address and a route** (`ip a`, `ip r`), does the **name** resolve (`dig`), is the **host** reachable (`ping`, `mtr`), is the **port** open (`nc -zv`), does the service **listen** (`ss -ltnp`), what does it **answer** (`curl -v`). The error message already helps: "connection refused" means that the host answered but nobody listens there. "Timed out" means that packets disappear, usually at a firewall. If that is not enough, `tcpdump` shows the truth on the wire.

## Learn
### Is it listening, and what does it answer?
{{code: net.sh#listen}}

### Where does the time go?
{{code: net.sh#timing}}

The values add up from the start. So connecting = `connect − dns`, and the server's thinking time = `first_byte − tls`, or `− connect` without TLS.

### Commands by question
| Question | Command |
|---|---|
| My addresses and routes | `ip -br a`, `ip r get 10.1.2.3` |
| Name | `dig +short shop.example.com`, `dig +trace …`, `getent hosts …` |
| Where on the way is loss? | `mtr -rwc 100 host` |
| Port open? | `nc -zv host 443` |
| Who listens? | `ss -ltnp` |
| Connections by state | `ss -tan \| awk 'NR>1 {n[$1]++} END {for (s in n) print s, n[s]}'` |
| Certificate | `openssl s_client -connect host:443 -servername host` |
| Packets | `tcpdump -ni eth0 'host 10.1.2.3 and port 443' -w x.pcap` |
| Errors of the card | `ip -s link`, `ethtool -S eth0` |
| Simulate delay and loss | `tc qdisc add dev eth0 root netem delay 100ms loss 1%` |

## Interview questions
### A service is not reachable. What are your steps?
From inside to outside: does it run, does it listen, on which address (127.0.0.1 or 0.0.0.0), does `curl` work on the machine itself, from the neighbour, from outside? The step where it stops is the place to search: service, firewall, route, load balancer, name.

### "Connection refused" or "timed out"?
Refused: a RST came back, so the machine is reachable but the port is closed. Timed out: no answer at all: firewall drops it, wrong address, machine is off. Reset in the middle: the other side or a device in between ended the connection.

### `ping` works, the website does not. Why?
Ping only tests ICMP. The port can be closed, the service can be down, TLS or the name can be wrong. The reverse happens too: ping blocked and website fine.

### What does it mean if a service listens on 127.0.0.1?
Only the machine itself can reach it. In containers this is a classic mistake: it must listen on 0.0.0.0.

### `netstat` or `ss`?
`ss` is the successor, faster and with more details: `ss -ti` shows RTT, retransmissions and window for each connection.

### Many connections in TIME_WAIT or CLOSE_WAIT?
**TIME_WAIT**: normal at the side that closes first. Too many: use keep-alive or a connection pool. **CLOSE_WAIT**: the other side has closed and **our program** has not: a bug in the application.

### How do you use tcpdump?
With a narrow filter, `-n` without name resolution, `-w` into a file, then open it in Wireshark. On busy machines limit with `-c 10000` and `-s 100`. Packets can contain personal data.

### Name resolution is wrong. Where do you look?
`getent hosts name` shows what programs see, including `/etc/hosts`. `dig` asks only DNS. Difference between both: hosts file or search domain. Then cache and TTL.

### How do you measure throughput and quality?
`iperf3` for throughput in both directions, `mtr` for loss along the way, `ss -ti` for retransmissions of a real connection.

### How do you test a slow or bad network?
`tc netem` on Linux, or a proxy such as toxiproxy between two services. Define values first: 100 ms, 1 per cent loss, 1 Mbit/s. Check timeouts, retries and messages.

## Traps
- Loss at one hop in `mtr` but not after it: the router just does not answer pings. Only loss that continues to the end counts.
- `curl` uses a proxy from the environment: compare with `--noproxy '*'`.
- Removing firewall rules on a remote machine, and with them your own access.

## Lead angle
Write these steps down as a one-page guide for the team. A tester who reports "port 443 open, TLS fine, 502 from the load balancer" saves the developers an hour.
