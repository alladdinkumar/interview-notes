---
title: Chat system
priority: 2
jd: Microservices / distributed systems
---
## Keywords to say
WebSocket · which server holds the connection? · store first, then deliver · sequence number per conversation · sent, delivered, read · offline: fetch from the last number · group fan-out · presence with heartbeat · reconnect storm · end-to-end encryption

## 30-second answer
Clients keep a **WebSocket** open to a connection server. A **directory** in Redis says which server a user is connected to. A message is first **stored** and gets a **sequence number** within the conversation, then the sender receives the confirmation and the message goes to the receiver's server. If someone is offline, a push message informs them, and on return the client asks for everything after its last number. So nothing is lost, even if delivery fails, and the order is clear. Duplicates are recognised by an ID from the client.

## Learn
### Requirements and numbers
One to one and groups up to 500, history, status, online display. 50 million daily users × 40 messages = 2 billion per day, 20,000 per second, peak 60,000. 10 million connections at a time, with 100,000 per server that is 100 servers.

### Draw it
{{diagram: chat}}

1. **Both clients at the edges.** "A permanent connection each."
2. **Connection servers.** "They hold only connections, no logic, so that releases rarely touch them."
3. **Chat service.** "Gives the number and stores."
4. **Messages.** "Key: conversation, sorted by number."
5. **Directory.** "User → server, expires without a heartbeat."
6. **Push for those offline.**

### The core in code
{{code: chat.py#chat}}

{{code: chat.py#check}}

## Interview questions
### Why WebSocket and not polling?
Server can send at any time, little overhead. Polling every second with 10 million users would be 10 million requests per second, mostly for nothing. Long polling as a fallback.

### How does a message reach a user on another server?
The directory gives the server, then directly by RPC or through a topic per server.

### How do you ensure the order?
Not by clocks: they differ. A sequence number per conversation, given at one place. Order across conversations is not necessary.

### What do one, two and blue ticks mean technically?
Stored, confirmed by the receiver's device, read. Each is a small message back, combined for groups.

### How do large groups work?
Up to some hundreds: one delivery per member online, message stored **once**. For channels with a million members: readers fetch it themselves.

### How do you store the messages?
Wide-column store such as Cassandra: partition by conversation (and month), sorted by number. Reading "the last 50" is then one access.

### A server with 100,000 connections fails. What happens?
All connect again at once. Clients wait a random time, servers limit new connections, login is cheap by token. Then each fetches from the last number.

### How does the online display work without overloading everything?
Heartbeat every 30 seconds with an expiry in Redis. Only tell those who are looking at the conversation. Slight inaccuracy is fine.

### What changes with end-to-end encryption?
The server sees only encrypted text: no search, no spam check by content, a key per device, several devices become harder.

### How would you test it?
Order and completeness with thousands of simulated clients that lose the connection at random: each finally has all messages exactly once in the right order. Many connections with little traffic (memory), many messages with few connections (CPU), reconnect storm, release of the connection servers while running, slow receiver, two devices, change of time zone.

## Traps
- Delivering before storing.
- Sorting by the client's clock.
- Load test with 1,000 connections and concluding something about a million.

## Lead angle
Choose one invariant and check it continuously in production too: "each conversation has no gap in its numbers". It finds loss without knowing the content.
