---
title: Waits and flaky tests
priority: 1
jd: Selenium, Flaky tests / reliability of suites
---
## Keywords to say
explicit wait for a condition · implicit wait: only for finding · never mix them · `sleep` is always wrong · wait for the result, not for time · `StaleElementReferenceException`: find it again · polling every 0.5 s · custom condition · fluent wait · intercepted click

## 30-second answer
Selenium does not know when my application is ready, so I have to tell it **what to wait for**. I use **explicit waits** for a condition that a user would see: the button is clickable, the spinner is gone, the cart shows 1. I do not use `sleep`, because it is too long on a fast day and too short on a slow one. I do not mix implicit and explicit waits, because the times can add up in surprising ways. A **stale element** means that the page was drawn again: I find the element again inside the wait.

## Learn
### Three kinds
| Wait | Works for | Use |
|---|---|---|
| Implicit | each `find_element` until it **exists** | leave it at 0 |
| Explicit | one condition, polls until it is true or time is over | the normal case |
| Fluent | explicit, with own polling and ignored exceptions | special cases |

### Explicit waits
{{code: waits.py#explicit}}

### Stale elements
The search field draws the list again. The old reference points to a node that no longer exists.

{{code: waits.py#stale}}

### Your own condition
{{code: waits.py#custom}}

### What usually makes a test flaky
| Cause | Sign | Remedy |
|---|---|---|
| Missing wait | fails on slow machines | wait for the result of the action |
| Page drawn again | stale element | find again, wait for the new state |
| Animation, overlay | click intercepted | wait until the overlay is gone |
| Shared data | fails only in parallel | own user and own data per test |
| Order | fails alone or in random order | no dependency between tests |
| Late request | wrong count | wait for the response or the changed text |

### A real case
While I tested the examples of this page, the first click after the login did nothing, with no error at all. No wait
helped. The cause was **Chrome itself**: the demo password `secret` is in lists of stolen passwords, and Chrome opened a
warning that swallowed the next click. The proof took one minute: the same steps with that check switched on and off.

```python
options.add_experimental_option("prefs", {"profile.password_manager_leak_detection": False})
```
The lesson: change **one** thing at a time and compare, and do not add waits by feeling.

## Interview questions
### Implicit or explicit wait?
Implicit applies to all searches and waits only until the element is in the DOM, not until it can be used. Explicit waits for exactly what I need. I use only explicit ones.

### Why not both?
The explicit wait calls `find_element`, and that call waits implicitly each time. A wait of 10 seconds can become 20, and checking that something is **absent** becomes slow.

### `presence`, `visibility` or `clickable`?
Presence: in the DOM. Visibility: also displayed with a size. Clickable: visible **and** enabled. Even then something can lie on top, so a click may still be intercepted.

### What is a `StaleElementReferenceException`, and how do you handle it?
The element was removed or replaced since I found it. Locate again, best with a wait that takes a **locator** and not an element, so each attempt searches again. A retry around everything only hides it.

### What is an `ElementClickInterceptedException`?
Another element would receive the click: a cookie banner, a spinner, a fixed header. Wait until it is gone, close it or scroll. A JavaScript click goes through and hides that a user could **not** click.

### How do you wait for an AJAX call?
Wait for its visible effect: rows are there, the spinner is gone, the total has changed. "Network is quiet" or `jQuery.active` is an implementation detail, and pages with polling are never quiet.

### How do you check that something does not appear?
There is no event for "nothing". Wait for a signal that the action is finished, for example the success message, and then check once. Or use a short time and accept it knowingly.

### Which timeout do you choose?
One default for the framework, for example 10 seconds, and named exceptions for slow steps. A long timeout costs nothing when the test passes, because the wait ends early. But an application that needs 9 seconds should be a finding, not a hidden wait.

### Your suite has 5% flaky tests. What do you do?
Measure: which tests, which error, which machine. Group by cause. Move the worst out of the gate with an owner and a date, fix by cause and not by test, and add a rule in reviews: no `sleep`. Report the rate each week.

## Traps
- `WebDriverWait(driver, 10).until(EC.visibility_of_element_located(By.ID, "x"))`: the locator must be **one tuple**.
- Waiting for the element that was already there **before** the action.
- `until_not` returns immediately if the thing has not appeared yet.
- Catching `TimeoutException` and continuing.

## Lead angle
"We added retries, now it is green" is the answer that costs you the lead role. Say: retries keep the pipeline moving **and** each retry is counted, because a flaky test can be a real race condition in the product. Tell of one that was.
