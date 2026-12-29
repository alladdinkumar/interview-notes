---
title: GraphQL and gRPC
priority: 2
jd: GraphQL / gRPC
---
## Keywords to say
single endpoint · query, mutation, subscription · resolver · N+1 and DataLoader · partial data with errors · depth and cost limit · introspection · Protocol Buffers · HTTP/2 · four call types · deadline · status codes · field numbers

## 30-second answer
**GraphQL** has one endpoint, and the client chooses the fields. The status is often 200 even when something failed, so I check the `errors` array, permission for **each field**, and limits for depth and cost. **gRPC** calls functions with binary Protocol Buffers over HTTP/2, supports streaming, and uses its own status codes. There I test deadlines, cancellation, streams and the compatibility of field numbers. REST is simple and cacheable, GraphQL suits varied screens, gRPC suits fast internal services.

## Learn
### Compared
| | REST | GraphQL | gRPC |
|---|---|---|---|
| Endpoint | Many | One | Methods of a service |
| Format | JSON, mostly | JSON | Binary, Protocol Buffers |
| Contract | OpenAPI, optional | Schema, always | `.proto`, always |
| Errors | HTTP status | 200 + `errors` | gRPC status |
| Caching | Built into HTTP | In the client | By hand |
| Browser | Yes | Yes | Through a proxy (gRPC-Web) |
| Best at | Public APIs | Many screens, one call | Internal, low latency, streams |

### GraphQL: partial success
```json
{
  "data": { "order": { "id": "17", "invoice": null } },
  "errors": [ { "message": "Invoice service unavailable", "path": ["order", "invoice"],
                "extensions": { "code": "UPSTREAM_ERROR" } } ]
}
```
HTTP status 200, half of the data. A test that checks only the status passes.

### The N+1 problem
A query for 50 orders with their customers may run 1 query for the orders and 50 for the customers. A **DataLoader** collects the keys and asks once.

{{code: nplus1.py#loader}}

### gRPC in a .proto file
```proto
syntax = "proto3";
service Orders {
  rpc Get(OrderId) returns (Order);                    // one, one
  rpc Watch(OrderId) returns (stream Status);          // server stream
  rpc Upload(stream Line) returns (Summary);           // client stream
  rpc Chat(stream Msg) returns (stream Msg);           // both
}
message OrderId { string id = 1; }                     // 1 is what travels, not the name
```

### gRPC status codes to know
| Code | Similar in HTTP | Retry? |
|---|---|---|
| OK (0) | 200 | |
| INVALID_ARGUMENT (3) | 400 | No |
| DEADLINE_EXCEEDED (4) | 504 | Only if idempotent |
| NOT_FOUND (5) | 404 | No |
| ALREADY_EXISTS (6) | 409 | No |
| PERMISSION_DENIED (7) | 403 | No |
| RESOURCE_EXHAUSTED (8) | 429 | After a pause |
| UNAVAILABLE (14) | 503 | With backoff, if repeating is safe |
| UNAUTHENTICATED (16) | 401 | After sign-in |

## Interview questions
### What changes when you test GraphQL and not REST?
No meaningful status code, so check `errors` and `data`. Combinations of fields are endless, so test resolvers separately and a set of real client queries. Permission per field. Performance per query, not per endpoint. The schema gives strong typing for free.

### What are queries, mutations and subscriptions?
Read, change, and receive events over an open connection. Queries may run in parallel, top-level mutations run in order. For subscriptions I test connect, event order, reconnect and lost events.

### How do you find N+1 problems?
Count the database queries in a test: 10 orders and 50 orders must need the **same** number. In tracing it appears as a long row of equal small spans.

### How do you test the security of a GraphQL API?
Very deep nested query, a thousand aliases in one request, batches used to guess passwords around the rate limit, field-level permissions through different paths (`user.orders` and `order.user`), introspection switched off or accepted on purpose, and error messages that suggest field names.

### How are GraphQL APIs versioned?
Usually not. New fields are added, old ones are marked `@deprecated`, and usage is tracked until nobody asks for them. In CI a schema comparison finds removed or changed fields.

### Why is gRPC faster than REST with JSON?
Small binary messages, many parallel calls on one HTTP/2 connection, generated code. The real gain depends on message size and network, so I measure and do not promise a factor.

### What are the four types of gRPC calls?
Unary, server streaming, client streaming, bidirectional. For streams I test: zero messages, very many, a slow reader (flow control), cancel in the middle, and the connection breaking in the middle.

### What is a deadline in gRPC?
The latest time for an answer, set by the client and **passed on** to the next services. Without one, a call may wait forever. I test that the server stops its work when the deadline has passed, and does not go on for nobody.

### How do you keep Protocol Buffers compatible?
Never change or reuse a field **number**, because the number travels and not the name. New fields get new numbers, removed ones are `reserved`. Types change only between compatible ones. The buf tool checks this in CI.

### How do you call a gRPC service by hand?
`grpcurl` with server reflection or the `.proto` file, or Postman. In automation I use the generated client in Python: `stub.Get(OrderId(id="17"), timeout=2)`, and catch `grpc.RpcError` to check `code()`.

### Why can load balancing be a problem with gRPC?
It keeps one long connection. A balancer that works on connections sends everything to one server. It needs a balancer that understands HTTP/2, or balancing in the client. A load test shows it at once: one server busy, the others idle.

### How would you load test gRPC or GraphQL?
k6 supports gRPC, including streams, and `ghz` is made for it. GraphQL is a normal POST, but I group results by **operation name**, otherwise everything appears as one endpoint. Use the real mix of queries.

## Traps
- Checking status 200 for GraphQL.
- "GraphQL is always faster."
- Changing a field number because the name was changed.
- gRPC calls without a deadline.

## Lead angle
When a team proposes GraphQL or gRPC, ask how errors, limits, caching and monitoring will work. These four are free with REST and must be planned here, and that is where the defects will be.
