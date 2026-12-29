---
title: HTTP/1.1, HTTP/2 and HTTP/3
priority: 1
jd: Networking / TCP-IP, API testing (REST), GraphQL / gRPC
---
## Keywords to say
keep-alive, 6 connections per host · head-of-line blocking · HTTP/2: binary frames, streams, multiplexing, HPACK · HTTP/3: QUIC, no blocking by TCP · ALPN chooses the version · WebSocket, SSE, long polling · gRPC on HTTP/2, trailers · CDN, cache headers

## 30-second answer
The meaning of HTTP, with methods, status codes and headers, is the same in all versions. What changes is the **transport**. HTTP/1.1 sends one request after the other per connection, so browsers open about six. **HTTP/2** divides everything into binary **frames** and sends many **streams** over **one** connection, with compressed headers. But underneath there is one TCP connection, and a lost packet stops **all** streams. **HTTP/3** runs over **QUIC**, where only the stream concerned waits. The gain is largest with loss and long distances, and small in the data centre.

## Learn
### HTTP/1.1 is readable text
{{code: http1.py#http1}}

### Comparison
| | HTTP/1.1 | HTTP/2 | HTTP/3 |
|---|---|---|---|
| Format | text | binary frames | binary frames |
| At the same time | one per connection | many streams | many streams |
| Transport | TCP | TCP, in practice with TLS | QUIC over UDP |
| Loss of one packet | stops one connection | stops all streams | stops one stream |
| Header | repeated in full | HPACK | QPACK |

### Which way for live data?
| | Direction | Use |
|---|---|---|
| Polling | client asks regularly | simple, delayed |
| Long polling | answer waits until there is something | old proxies |
| Server-sent events | server to client | news, progress, LLM output |
| WebSocket | both | chat, games, trading |

## Interview questions
### What changed from HTTP/1.1 to 2, and from 2 to 3?
1.1 to 2: many requests at once over one connection, binary, smaller headers. 2 to 3: QUIC in place of TCP, therefore no mutual blocking on loss, and a faster start.

### What is head-of-line blocking?
Something waits only because something else is ahead of it. In HTTP/1.1: a slow answer blocks the connection. In HTTP/2: a lost TCP packet blocks all streams. HTTP/3 solves both.

### What does multiplexing mean?
Frames of different streams are mixed on one connection and put together by stream number. So 100 small files need no 100 connections.

### How do client and server agree on the version?
In the TLS handshake with **ALPN**: `h2` or `http/1.1`. HTTP/3 is announced by the header `Alt-Svc` or a DNS record of type HTTPS.

### How does gRPC work?
Calls are HTTP/2 streams, messages are protocol buffers with length in front, the status comes at the end in the **trailers**. Four kinds: one to one, server stream, client stream, both directions.

### How do you balance the load with gRPC or HTTP/2?
Connections live long, so a layer 4 balancer sends everything from one client to one server. Needed: a layer 7 balancer or a client that distributes. In a load test, check the **distribution** over the servers.

### What must be considered when load testing HTTP/2?
Does the tool really speak HTTP/2? How many connections and streams does it open? A browser uses one connection, a tool perhaps one per user, or one for all.

### What happens when an idle connection is closed by the server?
The client may send just at that moment and gets a reset. So the client's idle time must be **shorter** than the server's. Otherwise there are rare 502 errors: a classic behind load balancers.

### How do you test a WebSocket?
Connect, send, receive, order, large messages, reconnect after interruption without loss, login expires during the connection, thousands of silent connections, behaviour when the server restarts.

### Which headers control caching?
`Cache-Control: max-age, no-store, private`, `ETag` with `If-None-Match` and answer 304, `Vary`. The worst defect: a personal page in a shared cache.

## Traps
- `no-cache` means "ask before use", `no-store` means "do not save".
- Combining files into one was right for HTTP/1.1 and is hardly useful for HTTP/2.
- Server push from HTTP/2 has been removed from browsers.

## Lead angle
Ask which protocol the load tool and the real clients use. If they differ, connection numbers, CPU for TLS and the distribution over servers all differ too, and the test answers another question.
