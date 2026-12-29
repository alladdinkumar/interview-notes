---
title: Routing, NAT, firewalls and VPN
priority: 2
jd: Networking / TCP-IP, Security testing, AWS
---
## Keywords to say
longest prefix wins · default route · OSPF inside, BGP between · NAT: many behind one address, table by port · stateful firewall · implicit deny, first match · security group (stateful), network ACL (stateless) · IPsec, TLS VPN, WireGuard · split tunnel · asymmetric routing · proxy, reverse proxy

## 30-second answer
A router looks in its table for the route with the **longest matching prefix** and sends the packet to the next hop. **NAT** replaces the private source address by a public one and remembers the port, so that the answer finds its way back. That is why connections from the inside work and those from the outside need a rule. A **stateful firewall** knows allowed connections and lets their answers through. When testing firewalls I check not only that the allowed traffic passes, but above all that everything **else is refused**, and what happens to open connections when a rule changes or a unit fails.

## Learn
### Longest prefix and NAT table
{{code: routing.py#route}}

{{code: routing.py#nat}}

### Firewall generations
| Kind | Decides by |
|---|---|
| Packet filter | address, port, single packet |
| Stateful | connection state in addition |
| Next generation | application, user, content, signatures of attacks |
| Web application firewall | HTTP requests: injection, bots |

## Interview questions
### How does a router choose the route?
Longest prefix first: `/24` beats `/16`. If equal: lower administrative distance, then lower metric.

### OSPF or BGP?
OSPF inside an organisation: each router knows the map and calculates the shortest path, reacts quickly. BGP between organisations: exchanges paths with rules, and policy counts more than speed.

### What is the difference between SNAT, DNAT and PAT?
SNAT changes the source, for the way out. DNAT changes the target, to publish a server. PAT shares **one** address among many by port numbers. That is the usual home router.

### NAT problems under load?
The table of ports is full: about 64,000 per public address and destination. New connections fail, old ones work. This also hits cloud NAT gateways and **load generators**, which then report errors of the network and not of the service.

### Security group or network ACL in AWS?
Security group: at the instance, **stateful**, only allow rules. Network ACL: at the subnet, **stateless**, so the answer needs its own rule, allow and deny, in numbered order.

### How do you test a firewall?
Rules: allowed, forbidden, order, implicit deny, logging. States: answer without request, expired session, fragments. Performance: throughput with different packet sizes, new connections per second, maximum connections, with inspection switched on. Failover: how many connections survive. Update of rules under load.

### How does an IPsec VPN work?
Phase 1 (IKE): the sides authenticate and agree keys. Phase 2: tunnel for the data (ESP). Typical errors: proposals do not match, wrong networks on both sides, NAT in between (UDP 4500), clocks. Large packets hang because the MTU is smaller.

### Site-to-site or remote access? Split tunnel?
Site-to-site connects networks, remote access single devices. With a split tunnel only company traffic goes through the VPN: less load, but the device is in two networks at once.

### What is asymmetric routing?
The way there and back differ. Harmless for routers. A stateful firewall sees only half of the connection and drops it.

### Proxy or reverse proxy?
A proxy stands for the **client**: filter, cache, anonymity. A reverse proxy stands before the **server**: TLS, load balancing, cache, protection.

### What is zero trust?
Being in the network is no reason for trust. Each access is checked by identity, device and context, and gets only what is necessary.

### What is SD-WAN?
Software controls several lines at a site and chooses by quality and rule: voice over the good line, backup over the cheap one. Test: make one line worse and measure how fast traffic moves.

## Traps
- "NAT is a firewall." It hides, but does not check.
- Testing only positive rules.
- Forgetting IPv6: rules for IPv4 do not cover it.

## Lead angle
For network products I use a matrix: function, scale, failure, upgrade, and mixed versions. Most customer cases come from the last three, while most test cases are often in the first.
