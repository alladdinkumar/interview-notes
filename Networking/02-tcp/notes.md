---
title: TCP
priority: 1
jd: Networking / TCP-IP, Performance / load testing
---
## Keywords to say
SYN, SYN-ACK, ACK · byte stream, no message borders · sequence number, ACK, retransmission · flow control: receiver's window · congestion control: slow start, CUBIC, BBR · FIN on each side, RST · TIME_WAIT, CLOSE_WAIT · Nagle and delayed ACK · keep-alive · backlog · head-of-line blocking

## 30-second answer
TCP gives an application a **reliable, ordered byte stream** between two endpoints. It starts with the **three-way handshake**, numbers all bytes, confirms them and repeats what is lost. Two brakes regulate the speed: **flow control** protects the receiver, by the window it announces, and **congestion control** protects the network, by a slow start and slowing down on loss. It ends with FIN in each direction, and the side that closes first stays in **TIME_WAIT**. For performance the most important consequences are: each new connection costs a round trip, loss hurts more over long distances, and reusing connections helps.

## Learn
### Life of a connection
{{diagram: tcp}}

### TCP is a stream, not a series of messages
A popular interview question and a real source of errors: two `send` calls can arrive as one `recv`, or one as many. So the protocol must mark the border, by a length or an end sign.

{{code: stream.py#framing}}

### Three calculations
{{code: stream.py#math}}

## Interview questions
### Explain the three-way handshake.
SYN with the client's start number, SYN-ACK with the server's number and the confirmation, ACK. After it both know that the other can send **and** receive, and the numbers are agreed.

### How does a connection end?
Each side closes its direction with FIN, and the other confirms. That can be four packets, often three. RST ends at once, for example when nobody listens on the port or the program crashed.

### What is TIME_WAIT, and why can it cause problems under load?
The side that closes first waits, on Linux 60 seconds, so that late packets do not get into a new connection. A client with many short connections to **one** destination uses up its ports: about 28,000 ports / 60 s, so about 470 per second. Solution: keep-alive, connection pool.

### How does flow control differ from congestion control?
Flow control: the receiver says how much space is free. Zero window means that the application does not read fast enough. Congestion control: the sender estimates how much the network can take.

### What is slow start?
Begin with about ten segments and double each round trip until loss or a limit. So short answers never reach full speed, and round trips count more than bandwidth.

### TCP or UDP?
TCP: everything must arrive in order: web, files, databases. UDP: small, quick, or new data is better than repeated old data: DNS, voice, games. QUIC builds reliability on top of UDP.

### What are Nagle's algorithm and delayed ACK?
Nagle collects small data until the last is confirmed. Delayed ACK waits up to 40 ms with the confirmation. Together they give pauses of 40 ms for small requests. Solution: `TCP_NODELAY`, or send all with one call.

### How does the sender notice loss?
Three repeated ACKs, or selective ACK: repeat at once (fast retransmit). Or no answer: waiting for the timeout, at least 200 ms on Linux. A lost first SYN costs one second.

### What is the backlog?
The queue of finished connections that the program has not yet accepted. If it is full, new SYNs are dropped, and clients see one-second delays under load. `ss -ltn` shows it: Recv-Q against Send-Q.

### What is a SYN flood?
Many SYNs with false addresses fill the table of half-open connections. Defence: SYN cookies, limits, filters upstream.

### Keep-alive in TCP and HTTP: the same?
No. HTTP keep-alive reuses a connection for several requests. TCP keep-alive tests after a long silence, by default two hours, whether the other side still exists. Firewalls often drop silent connections after minutes, without a message.

## Traps
- "The receiver gets the same pieces that were sent."
- "An ACK means that the application has processed it." Only the operating system has received it.
- Testing only on localhost, without delay or loss.

## Lead angle
Repeat load tests with 50 to 100 ms delay between client and server. Many services that seem fast in the laboratory make eight round trips one after the other, and nobody had noticed.
