---
title: API scenario questions
priority: 1
jd: API testing (REST), Defect management / RCA
---
## Keywords to say
reproduce with one request · compare environments · request ID · state before and after · race condition · unique constraint · blast radius · evidence · contract as referee · risk order

## 30-second answer
For each "what would you do" question about APIs: **reproduce** it with one request, **compare** a good and a bad case until a single difference remains, **follow the request ID** through the logs, name the cause with evidence, then add the test that would have found it. For "how would you test" questions: normal case, input, permission, repeats and parallel use, failure of dependencies, performance.

## Learn
### Two people book the last seat
The classic question about parallel use. The defect: both read "1 free", and both write.

{{code: last_seat.py#race}}

Ways to prevent it: one atomic statement (`UPDATE … SET free = free - 1 WHERE id = 5 AND free > 0`, then check the number of changed rows), a unique constraint on seat and event, a row lock (`SELECT … FOR UPDATE`), or a version number.

### Order of tests with little time
1. Sign-in and permission on writing endpoints
2. Money and data: create, change, delete
3. Normal case of the most used reads
4. Repeats and duplicates
5. Input limits
6. Error format, filters, sorting

## Interview questions
### An API returns different data in staging and production. How do you investigate?
Same request, both answers side by side. Then differences in order: version deployed, configuration and feature flags, data, cache, dependency versions, permissions of the user. The request ID leads to the logs. In most cases it is data or a flag.

### An API test passed yesterday and fails today with a 500. What do you do?
Run it alone to see if it is stable. Read the response and the server log by request ID. What changed since yesterday: code, configuration, data, certificate, dependency? If a deployment fits, compare with the version before. Then a defect with request, response, ID and the suspected change.

### How do you test two clients booking the last seat?
Create one seat. Start 20 requests at the same moment with a barrier. Expected: exactly one 201, nineteen 409, and one booking in the database. Repeat it 50 times, because a race does not appear every time.

### The developer says that your API defect is not valid. What do you do?
Go back to the contract: specification, OpenAPI file, other endpoints, HTTP standard. If the contract is silent, it is a **missing decision**, so the product owner decides, and the decision is written down. I bring the effect on the client, not an opinion.

### How do you test a payment API?
Sandbox cards for each result: accepted, declined, 3-D Secure, timeout. Then the hard cases: a double click, timeout **after** the charge, webhook before the response, partial refund, refund above the amount, currencies without decimals, and reconciliation of our records with the provider's.

### How do you test file upload through an API?
Zero bytes, exactly the limit, one byte more, wrong type with the right extension, file name with `../` or special characters, broken connection in the middle, parallel uploads, a harmless virus test file (EICAR), and then the download: same checksum, only for the owner.

### How do you test search?
Known data set. Exact, partial, no result, typing error, accents, special characters, very long text, ranking for agreed examples, filters with paging, rights (no result that the user may not open), and how soon new items appear.

### A customer reports inconsistent search results. Where do you begin?
Get one concrete example with time and query. Repeat it 20 times. If it alternates, suspect replicas or shards with different states, or a missing second sort key. If it depends on the user, suspect permission or personalisation. If it depends on time, suspect index delay or cache.

### How do you test a multi-tenant system for data leaks?
Two tenants with recognisable data. For every endpoint, use tenant A's token with B's IDs. Search, export, reports, cache keys, background jobs and error messages also need the check. I run it in CI with all endpoints from the OpenAPI file.

### How do you test an API that is slow only sometimes?
Collect many samples and split them: by instance, parameter, data size, time. Look at traces of the slowest 1%. Typical: cold cache, garbage collection, lock, one weak instance, a connection being created.

### A deployment must go out in one hour. Which API tests do you run?
Smoke tests, the changed endpoints with their permissions, the contract check, and the money path. I state what was not run, and watch error rate and latency for the first 30 minutes, with a rollback prepared.

### How would you introduce API testing to a team with only UI tests?
Take the slowest or most unstable UI tests, find the business rule each one checks, and move it to the API. Show time and stability before and after. After ten examples the team wants to go on by itself.

### Tell me about a critical defect you found in API testing.
Use situation, action, result. Good stories: another user's data by changed ID, double payment by repeated request, missing server check behind a hidden button. Finish with the prevention for **all** endpoints, not only this one.

### How do you test data privacy rules in an API?
Export contains everything about the person, deletion really removes it (also in search, logs and backups by the agreed date), consent is respected, only needed fields are returned, and there is no personal data in addresses or logs.

### Write a function that validates an API response in an interview. What do you show?
Required fields, types, business rule, clear messages that list **all** problems and not only the first, and a test for wrong input. Say the edge cases aloud: missing field, null, `true` as a number, extra field.

### How do you test an API gateway?
Routing, sign-in at the edge, limits per client, size limits, timeouts, headers added and removed, versions, and that services cannot be reached **around** it.

## Traps
- Answering with a tool before asking about the risk.
- Forgetting the state in the database after an error.
- One run of a race test.
- "Works on staging" as the end of the analysis.

## Lead angle
Keep a list of ten standard risks (permission, repeat, parallel, timeout, limits, paging, time zone, size, encoding, privacy) and go through it with the developer **before** coding. Fifteen minutes at the start saves the most defects.
