---
title: Estimation
priority: 1
jd: Performance / load testing, Microservices / distributed systems
---
## Keywords to say
100,000 seconds per day · 1 million per day = 12 per second · peak = 2 to 5 times the average · read to write ratio · payload × rate = bandwidth · storage × copies × years · Little's law · 80/20 for the cache · round boldly · result leads to a decision

## 30-second answer
I estimate in four lines: requests per second, storage, bandwidth, number of servers. A day has **about 100,000 seconds**, so one million requests a day are roughly 12 per second. For the peak I take three times that. Storage is number × size × copies × time. The number of servers follows from **Little's law**: requests in progress = rate × time. I round boldly, because the aim is a decision, for example "one database is enough" or "we need shards", and not an exact figure.

## Learn
### Numbers to know by heart
| | |
|---|---|
| Seconds per day | 86,400, say 100,000 |
| 1 million per day | 12 per second |
| 1 billion per day | 12,000 per second |
| Read from memory | 100 ns |
| Read from SSD | 100 µs |
| Within the data centre | 0.5 ms |
| India to US and back | 200 ms or more |
| One PostgreSQL server, simple queries | some 10,000 per second |
| One Redis | about 100,000 per second |
| One web service instance | 500 to 5,000 per second |
| 1 Gbit/s | 125 MB/s |

The throughput values are orders of magnitude. Measure your own.

### The four lines as a program
{{code: estimate.py#estimate}}

{{code: estimate.py#shortener}}

## Interview questions
### How do you get from daily users to requests per second?
Users × actions per user / 100,000, and three times that for the peak. 10 million users × 20 = 200 million a day = 2,000 per second, peak 6,000 to 7,000.

### How much storage for 500 million messages a day at 200 bytes over 5 years?
100 GB a day. × 365 × 5 = about 180 TB, with three copies 550 TB. So shards or a store made for it.

### How many servers are needed?
Peak rate / rate per instance **at the target latency**, plus reserve for the failure of one zone. 7,000 / 1,000 = 7, plus half for three zones: 11.

### How large should the cache be?
20 per cent of the daily data often receive 80 per cent of the reads. 200 million reads × 1 KB × 0.2 = 40 GB. So one or two nodes.

### How do you calculate connections or threads?
Little's law: 2,000 per second × 0.05 s = 100 at the same time. Double it for variation.

### What if the interviewer gives no numbers?
Make an assumption and say it. "I take 10 million daily users. If it is 100 times more, the storage part changes."

### Bandwidth for a video service?
1 million simultaneous viewers × 5 Mbit/s = 5 Tbit/s. That never comes from your own servers, so a CDN.

### How does an estimate become a load test?
Peak rate as the target load, ratio of reads and writes as the mix, storage after one year as the data volume in the test environment, latency target as the pass condition.

### How accurate do you have to be?
Factor of 2 to 3. What matters is whether the result is 100, 10,000 or 1 million.

## Traps
- Confusing bits and bytes: factor 8.
- Planning with the average.
- Calculating for five minutes and then not using the result.

## Lead angle
Compare the estimate with production after launch and write down the factor by which you were wrong. After three projects your estimates are better than those of any formula.
