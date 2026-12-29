---
title: More designs in short
priority: 2
jd: Microservices / distributed systems, ETL / data pipelines
---
## Keywords to say
video: chunks, transcoding, CDN, adaptive bitrate · autocomplete: trie, top k per prefix · crawler: frontier, politeness, seen set · file sync: chunks with checksums · nearby: geohash · documents together: OT, CRDT · telemetry: batch, buffer, backpressure · IDs: Snowflake · tickets: reservation with expiry

## 30-second answer
Most further tasks are the known blocks plus **one special idea**. I name this idea first, since it is what the task is about. Video: cut into pieces and prepare in several qualities. Autocomplete: store the best suggestions **per prefix** in advance. Nearby drivers: turn the map into **cells**, so that searching becomes looking up a key. File sync: transfer only changed **chunks**. Telemetry from a million devices: the devices must collect, compress and **wait at random** after a failure, otherwise they bring down the backend when it returns.

## Learn
### The special idea per task
| Task | Core idea | Difficult question |
|---|---|---|
| Video platform | upload in parts → queue → transcoding in parallel → CDN | first seconds quick, cost of the CDN |
| Autocomplete | top 10 per prefix prepared | fresh trends, spelling mistakes |
| Web crawler | frontier with a queue per host | politeness, traps, duplicates |
| File sync | chunks by checksum | two change the same file |
| Ride sharing | position in cells, updated every 4 s | assignment without double booking |
| Shared document | operations merged (OT or CRDT) | cursor, offline |
| Telemetry | buffer on the device, Kafka, storage by time | reconnect storm, duplicates |
| Unique IDs | time + machine + counter | clock goes backwards |
| Leaderboard | sorted set in Redis | millions of players: shards |
| Ticket sale | reservation with expiry, waiting room | bots, fairness |

### Autocomplete
{{code: small_designs.py#autocomplete}}

### Unique, sortable IDs
{{code: small_designs.py#snowflake}}

### Nearby drivers
{{code: small_designs.py#nearby}}

### Send only what has changed
{{code: small_designs.py#chunks}}

## Interview questions
### Design a video platform.
Upload in parts directly to the object store. Event → queue → divide the video, convert the pieces in parallel into several qualities, build a list (HLS or DASH). Delivery only through the CDN. The player measures bandwidth and chooses the quality **per piece** (adaptive bitrate). Views counted by events. Test: start time, share of stalling, change of network, broken files, very long videos.

### Design search autocomplete.
Collect queries, calculate daily and for trends every few minutes the top 10 per prefix, store in memory, divided by prefix. Browser waits 100 ms after typing and caches. Filter offensive suggestions. p99 below 100 ms. Test: letters of several languages, freshness, load is about five times that of normal search.

### Design a web crawler.
Frontier: queue per host with waiting time and priority. Fetch, check content by checksum, extract links, compare with the seen set (Bloom filter). Obey `robots.txt`. Traps: endless calendars, so limit depth and number per host. DNS cache.

### Design Dropbox.
Client divides files into chunks (4 MB), sends only unknown checksums. Metadata with a version in the database, chunks in the object store, message to other devices. Conflict: keep both versions, "copy of Asha". Test: interrupted upload, change during the upload, two devices offline, clock wrong, names with special characters.

### Design Uber's search for nearby drivers.
Drivers send a position every 4 seconds: 1 million drivers = 250,000 per second, so only into memory (Redis geo), by cell. Search: own cell and neighbours, then sort by travel time. Assignment: atomic reservation with 10 seconds to accept.

### Geohash or quadtree?
Geohash: cells of fixed size, simple as a key in a database, neighbours must be asked as well. Quadtree: cells become smaller where much is going on, in memory, more complex to update.

### Design Google Docs.
Changes as operations through WebSocket to one server per document, which puts them in order. **OT** transforms an operation against those that happened meanwhile. **CRDT** gives every character a unique position, merges without a centre, needs more memory. Save the operations and regularly a snapshot.

### Design a pipeline for telemetry of one million endpoints.
Agent: small local buffer with a limit, batches with compression, number per event. Entrance: stateless, checks and writes to Kafka at once, partition by device. Processing: remove duplicates, enrich, alarms on the stream. Storage: recent searchable, old as Parquet in the object store. After a failure: clients wait at random up to some minutes, server says with 429 when to return, important events first. Count sent and arrived to discover loss.

### Design a ticket sale for a big concert.
Waiting room that admits people at a fixed rate, reservation of a seat for 5 minutes with expiry, payment, then final. Unique constraint in the database against double selling. Limit per account. Read-only pages from the CDN.

### Which of these would you use as a performance exercise?
Telemetry and ticket sale: both have a **sudden** load instead of a constant one. For these a spike test after a failure is more important than the average.

## Traps
- Reciting the finished architecture before asking for the size.
- Forgetting the return after a failure.
- Transferring files through your own service instead of directly to the object store.

## Lead angle
Prepare three designs perfectly and the others by their core idea. In the round, connect the unknown task to a known one aloud: "this is like notifications, but with a deadline".
