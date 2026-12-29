---
title: Layers, addresses and subnets
priority: 1
jd: Networking / TCP-IP
---
## Keywords to say
OSI 7, TCP/IP 4 · encapsulation · MAC in the same network, IP end to end, port to the process · switch layer 2, router layer 3 · ARP · CIDR, mask, broadcast · private ranges · MTU 1500, MSS 1460 · VLAN · IPv6: 128 bits, no broadcast · ICMP

## 30-second answer
Layers divide the work: each one uses the one below and packs the data into its own header. **Ethernet** carries a frame inside one network by **MAC address**, **IP** carries a packet across networks by **IP address**, **TCP or UDP** bring it to the right process by **port**, and above it is the application, such as HTTP. On the way from router to router the MAC addresses change at each hop, while the IP addresses remain, apart from NAT. For testing the model is a search plan: I check from the bottom upwards and know at which layer it stops.

## Learn
### Layers
| OSI | Name | Examples | Unit | Typical fault |
|---|---|---|---|---|
| 7 to 5 | application | HTTP, DNS, TLS | message | 502, wrong certificate |
| 4 | transport | TCP, UDP, QUIC | segment, datagram | port closed, retransmissions |
| 3 | network | IP, ICMP | packet | no route, wrong mask |
| 2 | link | Ethernet, Wi-Fi, VLAN | frame | wrong VLAN, duplicate MAC |
| 1 | physical | cable, radio | bits | cable, CRC errors |

### Build and read a packet
{{code: packet.py#packet}}

### Subnets
{{code: packet.py#subnets}}

| Mask | Addresses | Usable |
|---|---|---|
| /24 | 256 | 254 |
| /26 | 64 | 62 |
| /30 | 4 | 2 |

Private: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. Others: `127.0.0.0/8` own machine, `169.254.0.0/16` no address received by DHCP, `100.64.0.0/10` provider NAT.

## Interview questions
### Explain the OSI model.
Seven layers from the bit to the application. Give an example for each instead of only the names, and add that practice mostly uses four: link, internet, transport, application.

### What is the difference between a switch and a router?
A switch connects devices **in** one network and forwards by MAC address. A router connects **networks** and forwards by IP address.

### What does ARP do?
It finds the MAC address for an IP address in the same network: a question to all, an answer to one. Attack: ARP spoofing, false answers. For another network the MAC address of the **gateway** is needed.

### Two computers, 192.168.1.10/24 and 192.168.2.10/24, on one switch. Can they talk?
Not directly: each sees the other in a foreign network and sends to its gateway. They need a router or a common mask such as /22.

### What are MTU and MSS, and which errors do they cause?
MTU: largest packet on a link, usually 1500 bytes. MSS: largest TCP payload, 1460. With a VPN there is less room. If large packets are dropped and the ICMP message is blocked, small requests work and large answers **hang**. Test: `ping -M do -s 1472 host`.

### What is a VLAN?
Several separate networks on one switch, marked by a tag with a number (802.1Q). Between VLANs a router or firewall is needed.

### What does ICMP do?
Messages about the network: host not reachable, TTL expired, packet too big, echo. `ping` and `traceroute` use it. Blocking all of it breaks MTU discovery.

### How does traceroute work?
It sends packets with TTL 1, 2, 3 … Each router where the TTL reaches zero reports back. So the path becomes visible.

### What changes with IPv6?
128-bit addresses, no broadcast, neighbour discovery rather than ARP, no fragmentation by routers, usually no NAT. Test: does the application also work with **only** IPv6, in logs, filters and address fields?

### What are the well-known ports?
22 SSH, 25 SMTP, 53 DNS, 80 HTTP, 443 HTTPS, 3306 MySQL, 5432 PostgreSQL, 6379 Redis, 3389 RDP, 9092 Kafka.

### Unicast, broadcast, multicast, anycast?
To one, to all in the network, to a group, to the **nearest** of several with the same address. DNS servers and CDNs use anycast.

## Traps
- "TCP/IP has seven layers."
- Forgetting network and broadcast address when counting hosts.
- TLS does not fit exactly into one layer. Say "between transport and application".

## Lead angle
Use the layers as a template for bug reports: "Layer 3 fine, layer 4 fine, TLS handshake breaks off after the server hello". This directs the ticket to the right team at once.
