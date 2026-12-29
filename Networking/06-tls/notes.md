---
title: TLS and certificates
priority: 1
jd: Networking / TCP-IP, Security testing
---
## Keywords to say
confidential, unchanged, genuine · asymmetric for the start, symmetric for the data · (EC)DHE: forward secrecy · certificate chain, root, intermediate · SNI, ALPN · TLS 1.3: one round trip · mTLS · expiry, name, chain, revocation · pinning · 0-RTT replay

## 30-second answer
TLS gives a connection three properties: nobody can **read** it, nobody can **change** it, and I know **who** the server is. In the handshake both sides agree on a secret with **Diffie-Hellman** without sending it. The server proves its identity with a **certificate** and a signature. After that, fast symmetric encryption such as AES-GCM is used. TLS 1.3 needs only one round trip and has removed the old weak methods. In tests I check expiry, host name, **complete chain**, allowed versions, and that clients really **refuse** wrong certificates.

## Learn
### TLS 1.3 step by step
1. **ClientHello**: versions, ciphers, name of the server (SNI), own key share.
2. **ServerHello**: choice, own key share. From here on everything is encrypted.
3. **Certificate** and signature over the previous messages: "it is really me".
4. **Finished** from both: nothing was changed on the way.
5. Data.

### How two agree on a secret in public
{{code: dh.py#dh}}

An attacker in the middle could agree a secret with each of them. That is why the server **signs** its part, and the certificate says whose signature it is.

### How a client checks a certificate
| Check | Error if not |
|---|---|
| Name fits (`subjectAltName`) | name mismatch |
| Time valid | expired |
| Chain up to a known root | unknown issuer |
| Signature correct | bad signature |
| Purpose: server | unsuitable purpose |
| Not revoked (OCSP, lists) | revoked, often not checked |

## Interview questions
### Walk through a TLS handshake.
Say the five steps above. Then the difference to TLS 1.2: there two round trips, and key exchange with RSA without forward secrecy was possible.

### Why both symmetric and asymmetric encryption?
Asymmetric solves the exchange with strangers but is slow. Symmetric is faster by orders of magnitude but needs a shared secret. So: asymmetric for the start, symmetric for the data.

### How do certificates and authorities establish trust?
The operating system or browser has a list of roots. A root signs intermediates, these sign server certificates. The server must send **itself and the intermediates**, not the root.

### It works in the browser but not with curl or Java. Why?
Usually the **intermediate certificate** is missing. Browsers load or remember it, other programs do not. `openssl s_client -connect host:443 -servername host` shows the chain. Or: a different list of roots, for example a company proxy.

### What is mTLS, and why use it between services?
The client shows a certificate too. So both know each other, without passwords, for example in a service mesh. Test: without, with an expired and with a foreign certificate: each must be refused.

### What is forward secrecy?
Every connection has its own temporary keys. Whoever steals the server key later cannot decrypt old recordings.

### What is SNI?
The name of the desired server in the first message, so that one address can serve many domains. It is readable for everyone, unless Encrypted Client Hello is used.

### How do you test the TLS configuration?
Tools: `testssl.sh`, `sslyze`, `nmap --script ssl-enum-ciphers`. Check: only 1.2 and 1.3, no weak ciphers, HSTS, redirect from HTTP, expiry date.

### How do you prevent expired certificates?
Automatic renewal with ACME and an alert 21 and 7 days before. The maximum lifetime of public certificates is falling step by step (200 days since March 2026, 47 days planned from 2029), so manual renewal is no longer an option.

### Self-signed certificates in the test environment?
Better: an own test authority, whose root is installed on the test machines. Whoever writes `verify=False` in tests also stops noticing real errors, and the line likes to end up in production.

### What does TLS cost?
One round trip and some CPU per new connection, hardly anything per byte. So reuse connections and sessions. Many new connections per second are the expensive case in a load test.

### What is the topic of post-quantum about?
Recorded traffic could be decrypted later by quantum computers. Therefore browsers and servers already use hybrid key exchange (X25519 with ML-KEM). The first message becomes larger, and that has exposed errors in old devices.

## Traps
- "SSL" is the old name, all SSL versions are insecure.
- The lock says that the connection is protected, not that the shop is honest.
- An encoded value (Base64) is not encrypted.

## Lead angle
Put the expiry dates of **all** certificates, including internal ones and those of partners, on one dashboard. An expired certificate is one of the few outages that can be predicted to the second.
