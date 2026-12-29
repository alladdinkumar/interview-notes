---
title: News feed
priority: 2
jd: Microservices / distributed systems
---
## Keywords to say
fan-out on write, fan-out on read, hybrid · celebrity problem · feed cache holds IDs only · cursor, not page number · ranking · eventual consistency · hydrate · object store and CDN for pictures · hot key · read your own writes

## 30-second answer
A feed shows the posts of people I follow, newest or best first. **Fan-out on write**: at posting, the ID goes into the prepared list of every follower. Reading is very quick, but one post by someone with 50 million followers means 50 million writes. **Fan-out on read**: the feed is put together on opening, so reading is expensive. I take the **hybrid**: normal users on write, the few very large accounts on read. The lists contain only IDs, contents come from a cache. New posts may appear a few seconds late, but my own at once.

## Learn
### Requirements and numbers
Post, follow, read feed. 100 million daily users × 10 openings = 1 billion reads per day, 12,000 per second. 10 million posts a day = 120 per second × 200 followers = 24,000 list entries per second. Feed below 200 ms at p99.

### Draw it
{{diagram: feed}}

1. **Write path at the top.** "Store the post, then an event."
2. **Fan-out workers.** "They put the ID into the followers' lists."
3. **Feed cache.** "Per user the last 500 IDs."
4. **Read path at the bottom.** "List plus posts of large accounts, merge, add contents."

### The core in code
{{code: feed.py#feed}}

{{code: feed.py#check}}

## Interview questions
### Fan-out on write or on read?
| | On write | On read |
|---|---|---|
| Reading | very quick | slow, many sources |
| Writing | expensive with many followers | cheap |
| Inactive users | wasted work | none |

Hybrid: threshold for example at 10,000 followers, and no lists for users who have not come for 30 days.

### Why only IDs in the list?
Small, and a changed or deleted post needs changing at one place only. Contents are then fetched together (hydrate).

### How do you page through a feed?
Cursor: "older than this ID". With page numbers entries appear twice or are missing when new posts arrive.

### Someone unfollows or blocks. What happens to the lists?
Filter when reading, clean up in the background. For blocking the filter must work at once.

### How does ranking come in?
Collect some hundred candidates, calculate a score (closeness, freshness, kind), sort, ensure variety. If the ranking service is slow: order by time as a substitute.

### How do you make sure that I see my own post at once?
Add it on the client, or read one's own latest posts directly from the primary database.

### A post goes viral. What becomes the bottleneck?
The key of that one post in the cache. Help: a copy in the memory of each service, several copies of the key, CDN for the picture. Count likes with distributed counters.

### How would you test it?
Create graph data with a **realistic distribution**: most have few followers, some have millions. Check: each follower sees the post within N seconds, no duplicates while paging, blocked never visible. Load: reading and a post of a celebrity at the same time. Failure: worker stops, then catches up. Ranking: comparison with recorded cases.

## Traps
- Only fan-out on write, without mentioning celebrities.
- `OFFSET` for paging.
- Test data in which each user has exactly 200 followers.

## Lead angle
The measure for this system is **freshness**: time from posting until visible for 99 per cent of the followers. It connects technique with experience. Put a synthetic account into production that measures it all the time.
