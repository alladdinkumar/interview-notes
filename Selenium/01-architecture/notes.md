---
title: Architecture of Selenium
priority: 1
jd: Selenium
---
## Keywords to say
client library · W3C WebDriver protocol: HTTP and JSON · browser driver · session ID · real browser events · Selenium Manager finds the driver · BiDi: WebSocket, events · CDP is Chrome only · Grid · no built-in test runner

## 30-second answer
Selenium has three parts. My test calls the **client library**. The library sends each command as an **HTTP request with JSON** to the **browser driver**, such as chromedriver. The driver is written by the browser vendor and controls the real browser. This protocol is the **W3C WebDriver standard**, so the same test works with Chrome, Firefox, Edge and Safari. Each command is one round trip, and that explains two things: remote runs are slow with many small calls, and the library does not know what happens in the page between two commands, so I must **wait** explicitly. Selenium 4 adds **BiDi**, a WebSocket over which the browser can send events, for example console messages.

## Learn
{{diagram: flow}}

### What really goes over the wire
This program uses no Selenium commands, only HTTP. It shows that there is no magic.

{{code: wire.py#wire}}

### The Selenium family
| Part | Purpose |
|---|---|
| WebDriver | The interface that controls browsers |
| Selenium Manager | Finds or downloads the right driver and browser (since 4.6) |
| Grid | Distributes sessions to several machines |
| IDE | Records and plays simple flows |

### Selenium 3 and 4
| | 3 | 4 |
|---|---|---|
| Protocol | JSON Wire, translated by the driver | W3C only |
| Options | `DesiredCapabilities` | `ChromeOptions`, `FirefoxOptions` |
| Driver | Download by hand or with a helper | Selenium Manager |
| New | | relative locators, new window or tab, BiDi, element screenshots, new Grid |

## Interview questions
### What happens when you call `driver.get(url)`?
The library sends `POST /session/{id}/url` to the driver. The driver tells the browser to navigate and answers after the page has reached the wanted **page load strategy**, normally the `load` event. Data that JavaScript loads later is not included.

### Which page load strategies exist?
`normal` waits for `load`, `eager` for `DOMContentLoaded`, `none` returns at once. `eager` can save much time when images and trackers are slow. You need good explicit waits then.

### `driver.close()` or `driver.quit()`?
`close` closes the current window. `quit` ends the session, closes all windows and stops the driver process. Without `quit`, dead chromedriver processes collect on the build machine.

### Is Selenium an automation framework?
No, it is a library that controls browsers. Runner, assertions, reports, test data and structure come from pytest or TestNG and from your own code.

### What is a WebElement?
A reference: the ID of a node in the DOM of this session. If the page draws the node again, the ID points to nothing, and you get a `StaleElementReferenceException`.

### WebDriver BiDi or CDP?
**CDP** is the private debugging protocol of Chromium: powerful, tied to the version, not for all browsers. **BiDi** is the W3C standard with the same idea: a connection in both directions, with events for console, network and scripts. New code should use BiDi.

### Why can Selenium not test Windows dialogs?
WebDriver only controls the page. For uploads, send the path to the `<input type="file">` and no dialog opens. For real desktop apps use a tool such as WinAppDriver or pywinauto.

### How does headless mode differ?
`--headless=new` is the same browser without a window. The old mode was a separate implementation and behaved differently. Set the window size, as the default is small and can give a mobile layout.

### What are the limits of Selenium?
No captcha, no two-factor codes without a test hook, no performance measurement, slow compared with API tests, and it only sees one page at a time. Say what you do then: test hooks, API for preparation, a load tool for load.

## Traps
- "Selenium talks directly to the browser." There is a driver in between.
- Mixing old tutorials with Selenium 4: `find_element_by_id` and `desired_capabilities` are gone.
- Downloading drivers by hand into the repository.

## Lead angle
The question behind the question is "why is your suite slow, and why is it flaky?" Answer from the architecture: many round trips, and no knowledge of the state of the page. So: prepare by API, use few and strong waits, and keep UI tests for the journeys only the UI can prove.
