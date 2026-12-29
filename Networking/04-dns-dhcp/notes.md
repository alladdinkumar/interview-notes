---
title: DNS and DHCP
priority: 1
jd: Networking / TCP-IP
---
## Keywords to say
resolver, root, TLD, authoritative · recursive and iterative · A, AAAA, CNAME, MX, TXT, NS, SRV · TTL · negative caching · DHCP: discover, offer, request, acknowledge · split horizon · DNSSEC, DoH, DoT · "It is always DNS"

## 30-second answer
DNS turns a name into an address. My computer asks a **resolver**, and it asks the root server, then the server for `.com`, then the **authoritative** server of the domain, and stores the answer for the duration of the **TTL**. Most problems come from caches at several levels: browser, operating system, resolver. So before moving a service I lower the TTL days in advance. DHCP gives a device its address, mask, gateway and DNS server in four steps: **discover, offer, request, acknowledge**.

## Learn
### Ask and answer in bytes
A DNS message is simple enough to build by hand. This example talks to a small server of its own.

{{code: dns.py#dns}}

### Kinds of records
| Kind | Content |
|---|---|
| A, AAAA | IPv4, IPv6 address |
| CNAME | another name for this one |
| MX | mail server with priority |
| TXT | free text: SPF, proof of ownership |
| NS | responsible name servers |
| SRV | host and port of a service |
| PTR | name for an address |
| CAA | who may issue certificates |

## Interview questions
### What happens during a DNS query?
Browser cache, system cache, hosts file, then the resolver. If it has nothing stored, it asks root, TLD and authoritative server in turn. Then the answer goes back and is stored at each level.

### Recursive or iterative?
**Recursive**: "give me the final answer", client to resolver. **Iterative**: "tell me who knows more", resolver to the servers.

### You changed an A record, but some users still reach the old server. Why?
Old answers are valid until the TTL ends, and some programs keep them longer. Java, for example, can cache for a long time, and open connections stay anyway. So: lower the TTL beforehand, run both servers in parallel, watch the traffic on the old one.

### A or CNAME?
A points to an address, CNAME to a name. At the top of the domain (`example.com`) a CNAME is not allowed next to other records, so providers offer ALIAS or ANAME.

### What is the difference between NXDOMAIN, SERVFAIL and NOERROR without an answer?
NXDOMAIN: the name does not exist. SERVFAIL: the server could not find out, for example a DNSSEC error. NOERROR without answer: the name exists but not this kind of record, such as AAAA. Negative answers are cached too.

### How can DNS distribute load?
Several A records in turn, by region, by weight, by health. Limits: TTL, and clients that keep one address. So it is only the coarse level above a real load balancer.

### Explain DHCP.
**Discover** as a broadcast, **offer** from the server, **request** by the client, **acknowledge**. The address is lent for a time and renewed after half of it. No server: address from `169.254`. In other networks a relay forwards the question.

### How do you test DNS failures?
Resolver does not answer (is there a second one, and how long is the pause? Often **5 seconds**), wrong address, NXDOMAIN, slow answer, change during the run. The application must keep working with old values or fail clearly.

### Names in Kubernetes?
`service.namespace.svc.cluster.local`. Because of `ndots:5` an external name is first tried with all search domains, so several useless queries. A dot at the end avoids this.

### What are DNSSEC, DoT and DoH?
DNSSEC **signs** answers against forgery but does not encrypt them. DoT and DoH **encrypt** the way to the resolver.

### What is DNS cache poisoning?
A false answer gets into the cache of the resolver and leads many users to the attacker. Random ports and IDs make it harder, DNSSEC prevents it.

## Traps
- `ping` or `nslookup` shows another result than the application: hosts file, other resolver.
- Load tests that resolve the name once hit only one server.
- "Propagation takes 48 hours": it is the TTL that counts.

## Lead angle
Put the DNS time in the performance report as its own column. If a request occasionally takes exactly 5 seconds longer, I look at the resolver first: this is the usual waiting time before the second attempt.
