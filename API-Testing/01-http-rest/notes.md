---
title: HTTP and REST for testers
priority: 1
jd: API testing (REST)
---
## Keywords to say
method semantics · safe and idempotent · status code classes · 401 vs 403 · resource · stateless · headers · pagination by cursor · ETag and If-Match · content negotiation · error body · rate limit and Retry-After

## 30-second answer
REST describes **resources** with addresses, changed through standard HTTP methods, without session state on the server. As a tester I check five things for each call: **status, body, headers, side effect and time**. The details that find defects are idempotency, exact error codes, pagination at the edges, and access to other people's resources. A 200 on its own proves very little.

## Learn
### Methods
| Method | Use | Safe | Idempotent |
|---|---|---|---|
| GET | Read | Yes | Yes |
| HEAD | Headers only | Yes | Yes |
| POST | Create, or start an action | No | **No** |
| PUT | Replace completely | No | Yes |
| PATCH | Change some fields | No | Not guaranteed |
| DELETE | Remove | No | Yes |

**Safe** means it changes nothing. **Idempotent** means that doing it twice leaves the same **state** as once. The second DELETE may answer 404 and is still idempotent, because the state is the same.

### Status codes that interviewers ask about
| Code | Meaning | Typical mistake |
|---|---|---|
| 200 / 201 / 202 / 204 | OK / created / accepted, not finished / no body | 200 for a creation |
| 301, 308 / 302, 307 | Moved permanently / temporarily | 301 and 302 may turn POST into GET |
| 304 | Not changed, use your copy | |
| 400 | Request is malformed | Used for everything |
| 401 | **Who are you?** Missing or invalid sign-in | Mixed up with 403 |
| 403 | I know you, and you **may not** | |
| 404 | Not there, or hidden from you | |
| 409 | Conflict with the present state | 500 for duplicates |
| 412 | Precondition failed: someone else changed it | |
| 422 | Format fine, content breaks a rule | |
| 429 | Too many requests | No `Retry-After` |
| 500 / 502 / 503 / 504 | Our fault / bad answer from behind / overloaded / behind too slow | Stack trace in the body |

### Where does a value belong?
**Path**: which resource, `/orders/17`. **Query**: filter, sort, page, `?status=paid`. **Header**: about the message, such as token, format, trace ID. **Body**: the content. Never put secrets in the address, because addresses are logged.

### Changes at the same time: ETag
1. GET returns `ETag: "v3"`.
2. PUT with `If-Match: "v3"`.
3. If someone else has saved v4, the answer is **412**, and no work is lost. Without this, the last writer silently wins.

{{code: http_rules.py#retry}}

## Interview questions
### What does REST really require, compared with "JSON over HTTP"?
Resources with addresses, standard methods with their meaning, stateless requests, cacheable answers, layers, and links between resources. Most real APIs skip the links, so people call them "REST-like". I test the promises that the team actually makes.

### Which methods are idempotent, and why does a tester care?
GET, HEAD, PUT and DELETE. Networks lose responses, so clients repeat calls. If the operation is not idempotent, a repeat creates a second order. My test sends the same request twice and compares the **state**, not only the responses. For POST I check support for an idempotency key.

### PUT or PATCH: how do you test each?
PUT replaces: leave a field out and check that it is cleared or rejected, as documented. PATCH changes only what was sent: every other field must stay the same. For both: unknown field, null against missing, read-only field, and two updates at once.

### When do you expect 400, 401, 403, 404, 409 and 422?
Use the table. One subtle point: for another user's order, many APIs return **404** and not 403, so that attackers cannot learn that it exists. Either is fine if it is consistent.

### How do you check a response beyond the status code?
Schema and types, values against the input and the database, headers (type, cache, security), no extra sensitive fields, response time, and the side effect: does a later GET show it, was the message sent?

### How do you test pagination?
Empty list, one item, exactly one page, one more than a page, last page, page size 0, 1, maximum, maximum + 1, negative and text. Then the important one: insert or delete an item **while paging**. With offsets, items are skipped or repeated. With a cursor they should not be. Finally: all pages together contain each item exactly once.

### How do you test filtering and sorting?
Each filter alone, combinations, no match, special characters, upper and lower case, time zones for dates. Sorting: equal values need a stable second key, nulls, both directions, and sorting together with paging.

### What should an error response contain?
Correct status, a stable machine-readable code, a message for people, the field concerned, and a request ID. It must not contain stack traces, SQL or internal addresses. There is a standard form, "problem details", with type, title, status and detail.

### REST, SOAP and GraphQL: how do they differ for testing?
SOAP: XML with a strict WSDL contract, so validate against it, and note that errors come as a Fault. REST: many endpoints, status codes, loose contract unless OpenAPI is used. GraphQL: one endpoint, 200 even with errors, and the client chooses the fields, so depth and cost need tests.

### What is content negotiation?
The client asks with `Accept`, the server answers with `Content-Type`. I test an unsupported type (406), an unsupported body type (415), and character sets with non-English names.

### How do you test HTTP caching?
Read `Cache-Control` and `ETag`. The second request gives 304 or comes from the cache. After an update, the new value must appear within the promised time. Most important: a private answer must never be cached for another user, so check `private` or `no-store`.

### How do you test rate limiting?
Send the limit, then one more: 429 with `Retry-After`. After that time it works again. The limit counts per user, not for all. It should also protect sign-in. With several servers the count must be shared.

### API testing or UI testing: what are the advantages?
API tests are faster, more stable, run earlier and reach cases that the screen cannot produce. They do not see layout, browser problems or the whole journey. So business rules go to the API level, and a few journeys stay in the UI.

### What happens when you type an address and press Enter?
DNS lookup, TCP connection, TLS handshake, HTTP request, load balancer, application, database, response, then the browser builds the page and loads further files. For each step I can name a failure and how I would see it.

## Traps
- "DELETE is not idempotent because the second call returns 404."
- "401 means no permission."
- Checking only the status code.
- Forgetting headers: most caching and security defects are there.

## Lead angle
Agree on one page of API rules for all teams: error format, codes, paging, naming, idempotency keys. It removes half of the discussions in defect reports, and it can be checked automatically against the OpenAPI file.
