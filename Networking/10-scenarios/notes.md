---
title: Network scenarios
priority: 1
jd: Networking / TCP-IP, Defect management / RCA
---
## Keywords to say
from bottom to top · narrow down by halves · what works, what does not · one client or all · since when · name, route, port, TLS, HTTP · exact durations are clues: 40 ms, 200 ms, 1 s, 5 s, 60 s

## 30-second answer
For "what happens when you type a URL?" I tell the way in order: **name, connection, encryption, request, server, answer, display**, and offer to go deeper at any point. For faults I narrow down: is it one client or all, one server or all, the name or the address? I note **exact durations**, since many of them reveal the cause: one second is a lost SYN, five seconds a DNS server that does not answer, sixty seconds an idle timeout.

## Learn
### From the address bar to the page
{{diagram: url}}

1. The browser checks the address, HSTS and its cache.
2. **DNS**: name to address, by caches and resolver.
3. **TCP** handshake, or QUIC for HTTP/3.
4. **TLS** handshake, certificate check, choice of version by ALPN.
5. **HTTP** request with cookies. CDN: is there a copy?
6. Load balancer, web server, application, cache, database.
7. Answer with status, headers, HTML.
8. The browser reads the HTML, loads CSS, scripts and pictures, calculates the layout and paints.

### Durations that tell something
| Duration | Suspect |
|---|---|
| 40 ms | Nagle and delayed ACK |
| 200 ms and more | repeated TCP segment |
| 1 s, 3 s, 7 s | SYN lost once, twice, three times |
| 5 s | DNS server does not answer |
| 30 s, 60 s | timeout in application or balancer |
| 350 s | idle timeout of cloud balancers and NAT |

## Interview questions
### What happens when you type a URL and press Enter?
The eight steps above in one minute. As a performance tester add where time is lost: number of round trips, server time, size, blocking scripts.

### A service sees occasional latency spikes of 1 or 3 seconds. Which network causes do you check?
Lost SYN: full backlog, full NAT table, packet loss. Then DNS, new connections instead of reused ones, a bad instance behind the balancer. `nstat -az | grep -i -e retrans -e listen` shows repeats and overflows.

### The website works at home but not in the office. Why?
Proxy, firewall, other DNS server, TLS inspection with a company certificate, blocked UDP for HTTP/3, MTU with VPN. Compare step by step with `curl -v` from both.

### Small requests work, large ones hang. Why?
MTU problem: large packets are dropped and the notice (ICMP) is blocked. Test with `ping -M do -s 1472`. Frequent with VPN and tunnels. Remedy: adjust the MSS, allow ICMP.

### It works with the IP address but not with the name. Why?
DNS or, with HTTPS, the name in the certificate and SNI. `dig`, hosts file, search domain.

### Users get 502, 503 or 504. What is the difference?
502: the balancer received an invalid answer or a reset. 503: no server available or overloaded. 504: the server did not answer in time.

### The download is slow only from another continent. Why?
Round-trip time × window: too small buffers, plus loss. Solutions: CDN, larger window, BBR, several connections, HTTP/3.

### After a failover some clients still go to the old address. Why?
DNS cache, ARP cache (missing gratuitous ARP), open connections, connection pools without a maximum lifetime.

### An API works from the server but not from the browser. Why?
CORS: the browser asks beforehand with OPTIONS, and the answer lacks `Access-Control-Allow-Origin`. Or mixed content (HTTP in an HTTPS page), or cookies with SameSite.

### Throughput falls in the test although CPU and memory are free. What do you check?
Limit of the network card or cloud instance, ports used up at the load generator, connection pool, loss, one busy core for interrupts, NAT gateway.

### How would you test a chat or video feature under real conditions?
Profiles for Wi-Fi, 4G, train: bandwidth, delay, jitter, loss, and short interruptions. Expected behaviour per profile. Then change **during** the session.

### Two services cannot see each other in Kubernetes. What are your steps?
Pod running? Service has endpoints (`kubectl get endpointslices`)? Name resolves in the pod? Network policy? Right port and `targetPort`? Program listens on 0.0.0.0?

## Traps
- "The network" as an answer without evidence.
- Testing with ping only.
- Changing several things at once and not knowing in the end what helped.

## Lead angle
Collect such duration clues from your own cases in a table for the team. With it, a new tester finds in ten minutes what otherwise takes an experienced one a day.
