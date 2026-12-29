---
title: Network control and API tests
priority: 1
jd: Playwright, API testing (REST)
---
## Keywords to say
`page.route`: fulfil, abort, continue · test error states without breaking the server · `expect_response` · change the real answer · HAR record and replay · `APIRequestContext` shares cookies · prepare by API, check by UI · service workers can hide requests

## 30-second answer
Playwright can stand between page and server. With `page.route` I answer a request myself, change the real answer, delay or block it. So I can test what is hard to produce otherwise: an empty list, a 500, a slow answer, a strange product name. The same tool has an **API client** that shares cookies with the browser, so I create data by API and check it in the UI. I keep a few complete journeys **without** any mock, because a mocked test proves only the front end.

## Learn
### Answer, change, block, delay
{{code: network.py#route}}

### Wait for a response and check it
{{code: network.py#response}}

### API and UI together
{{code: network.py#api}}

### Record and replay
`page.route_from_har("shop.har", url="**/api/**", update=True)` records real answers once. Without `update` they are replayed. Quick to set up, but the recording gets old: refresh it on a schedule.

## Interview questions
### How do you test that the page handles a server error well?
Answer the request with 500 or `route.abort()`, then check message, retry button, and that entered data is not lost. No need to break a real server.

### What should be mocked, and what not?
Mock: third parties such as payment or maps, rare errors, slow answers. Do not mock the own backend in the few end-to-end journeys. And protect mocks against ageing with contract tests or a schema check.

### `expect_response` or `wait_for_response`?
In Python use the `with page.expect_response(...)` block **around** the action. If you start waiting after the click, a quick answer is already gone.

### How do you check that a request was sent with the right data?
`with page.expect_request("**/api/login") as info:` and then `info.value.post_data_json`. Useful for analytics events, which have no visible effect.

### Can Playwright replace an API test framework?
For tests close to the UI, yes. For a large API suite I prefer plain pytest with an HTTP client: no browser dependency, faster, easier for backend developers.

### How do you make a page wait or fail on a weak network?
Delay in the route handler, or for Chromium a CDP session with limited bandwidth. Check loading states, double clicks and timeouts.

### Which route wins if two match?
The one registered **last**. With `route.fallback()` it passes on to the next one. Context routes come after page routes.

### Requests do not appear in my route handler. Why?
A service worker may answer them. Set `service_workers="block"` in the context. Or the pattern does not match: `**/api/products` does not match a query string, `**/api/products*` does.

### How do you measure loading time with Playwright?
Read `performance` entries or web vitals with `page.evaluate`. It is good for a budget check in the pipeline with one user. It is not a load test.

## Traps
- Registering the route after `goto`.
- Mock data that the real server would never send.
- Forgetting `route.continue_()` in one branch: the request hangs until the timeout.

## Lead angle
Mocks move risk, they do not remove it. I show the team a small table: which journeys run without mocks, which with, and which contract test protects each mock. If the last column is empty, we have a gap.
