---
title: Locators and auto-waiting
priority: 1
jd: Playwright, Flaky tests / reliability of suites
---
## Keywords to say
role, label, text, test ID · locator is a description, not an element · strict: exactly one match · actionability: visible, stable, receives events, enabled · web-first assertions repeat · filter, chain, `nth` as last choice · no `wait_for_timeout` · `networkidle` is discouraged

## 30-second answer
A Playwright **locator** is a description of how to find an element, and it is evaluated again at each use. I choose what a **user** perceives: role and name, label, text, and a test ID if nothing else is stable. Before a click, Playwright checks that exactly one element matches and that it is **visible, stable, receives events and is enabled**. Assertions with `expect(locator)` repeat until they are true or the time is over. So I hardly ever write waits, and never fixed ones.

## Learn
### Order of choice
| Locator | Example |
|---|---|
| Role and name | `get_by_role("button", name="Log in")` |
| Label | `get_by_label("Email")` |
| Text | `get_by_text("Order confirmed")` |
| Test ID | `get_by_test_id("cart-count")` |
| CSS | `locator(".price")` |

`get_by_role` also tests accessibility on the way: if the button has no name for a screen reader, the test cannot find it.

### In use
{{code: locators.py#locators}}

### Actionability checks
| Check | click, check | fill |
|---|---|---|
| Visible | yes | yes |
| Stable (does not move) | yes | no |
| Receives events (nothing on top) | yes | no |
| Enabled | yes | yes |
| Editable | no | yes |
| Not inert (since 1.65) | yes | yes |

### Assertions: repeat or not
{{code: locators.py#assertions}}

## Interview questions
### What is the difference between a locator and an element handle?
A handle points to one DOM node and can become stale. A locator is a recipe and finds the current node each time. Element handles are discouraged.

### What is a strict mode violation?
The locator matches several elements, but the action needs one. Playwright refuses instead of taking the first. Narrow it with `filter`, a parent or the exact name. `.first` silences the error and often hides a mistake.

### What exactly does auto-wait do before a click?
It searches until exactly one element is there, waits until it is visible, does not move between two frames, is enabled, and really receives the click at that point. Then it scrolls and clicks. If a check fails, it starts again until the timeout.

### When is auto-wait not enough?
When the element is ready but the **application** is not: a button that is visible before its handler is attached (hydration), or data that is still old. Then wait for a sign with `expect`, or for the response.

### `expect(locator).to_have_text(...)` or `assert locator.inner_text() == ...`?
The first repeats. The second reads **once** and is the main source of flaky tests in Playwright suites.

### Is `wait_for_load_state("networkidle")` a good idea?
No, the documentation discourages it. Pages with polling or analytics are never quiet, and quiet does not mean finished. Wait for what the user sees.

### How do you choose one row in a table?
`page.get_by_role("row").filter(has_text="Pen").get_by_role("button", name="Delete").click()`.

### How do you handle iframes and shadow DOM?
`page.frame_locator("iframe[title=payment]").get_by_role("button")`, without switching back and forth. Open shadow DOM is searched automatically by CSS and role locators.

### Which timeouts exist?
Test (30 s in Playwright Test), expect (5 s), action and navigation (no own limit by default in Playwright Test, 30 s in the library). Set them centrally, not at each call.

### How do you handle a popup that appears sometimes?
`page.add_locator_handler(locator, handler)` closes it whenever it is in the way. Better: switch it off in the test environment.

## Traps
- `page.wait_for_timeout(3000)`: a `sleep` with another name.
- `force=True`: skips the checks and clicks what no user could click.
- `is_visible()` answers at once, without waiting. Use `expect(...).to_be_visible()`.
- Text locators ignore case and match parts, so "Note" also finds "Notebook". Use `exact=True`.

## Lead angle
Two rules in the linter save most reviews: no `wait_for_timeout`, and no plain `assert` on values read from the page. Rules that a tool checks do not need discussion between people.
