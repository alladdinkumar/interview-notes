---
title: Architecture of Playwright
priority: 1
jd: Playwright
---
## Keywords to say
one WebSocket connection · browser, context, page · context = fresh profile in milliseconds · driver process in Node.js · out of process, so tabs and origins are no problem · Chromium, Firefox, WebKit builds · auto-wait · events in both directions · sync and async API

## 30-second answer
Playwright talks to the browser over **one permanent connection** and not with one HTTP request per command, so the browser can report events at once: requests, console messages, navigation. That is the basis for its **auto-waiting** and for controlling the network. The structure is **browser → context → page**. A context is like a new private profile, with its own cookies and storage, and it is ready in milliseconds. So each test gets a clean context, while the expensive browser process is shared.

## Learn
{{diagram: objects}}

### Two users in one test
With contexts this is easy: a buyer and an administrator at the same time, without affecting each other.

{{code: contexts.py#contexts}}

### The three levels
| Object | What it is | Cost | Per |
|---|---|---|---|
| Browser | a running browser process | about a second | worker |
| Context | isolated session: cookies, storage, permissions, language | milliseconds | test |
| Page | a tab in this context | milliseconds | as needed |

### Where does the code run?
Python, Java and .NET start a small **driver** in Node.js, which speaks to the browser. For Chromium it uses the DevTools protocol, for Firefox and WebKit its own patched builds.

## Interview questions
### Why is Playwright less flaky than Selenium?
Three reasons: it waits before each action until the element can really be used, assertions repeat until they are true, and a locator is searched again each time, so there are no stale elements. It does **not** remove flaky tests caused by shared data or by the application.

### What is a browser context?
An isolated session inside one browser. Own cookies, local storage, cache, permissions, time zone, language and viewport. Two contexts do not see each other.

### Does Playwright test Safari?
It tests **WebKit**, the engine of Safari, in its own build. That finds most problems, but it is not Safari on a real iPhone. For a release I add a few checks on real devices.

### Which browsers does it use?
Its own versions of Chromium, Firefox and WebKit, tied to the Playwright version, so results can be repeated. Installed Chrome or Edge can be used with `channel="chrome"`.

### Sync or async API in Python?
Sync for normal tests with pytest: easy to read. Async when the test already runs in an event loop or controls many pages at once. Do not mix them in one process.

### Playwright library or Playwright Test?
The library controls browsers from any language. **Playwright Test** is the runner for TypeScript and JavaScript: fixtures, workers, retries, reports, UI mode. In Python the plugin `pytest-playwright` provides the fixtures.

### How do you handle several tabs?
`with context.expect_page() as info:` around the click, then `info.value` is the new page. No switching of a global state: each page is its own object.

### Can it test mobile?
It imitates devices: size, touch, user agent, for example `devices["iPhone 15"]`. That is a mobile **web page** test, not an app test. For apps use Appium or the native tools.

### What is Playwright MCP, and what are test agents?
The MCP server gives an AI agent control over the browser through the accessibility tree. The **test agents** (since 1.56) plan, write and repair tests. I treat their results like the code of a new colleague: a person reviews it, and above all checks **what is asserted**.

## Traps
- A new browser per test: slow. A new context is enough.
- `page` shared by several tests.
- Playwright version and browser version from different images in the pipeline.

## Lead angle
If asked "should we move from Selenium to Playwright?", start with the problem and not with the tool: how much time do we lose to flaky tests and long runs? Then a trial with the ten worst tests, for two weeks, and compare numbers. New tests in the new tool, old ones only when they need work.
