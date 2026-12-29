---
title: Frames, shadow DOM, windows, dialogs, files
priority: 1
jd: Selenium
---
## Keywords to say
switch to frame and back · shadow root · window handles · alert: accept, dismiss, text · upload: send the path to the input · `Select` only for real `<select>` · Actions: hover, drag, keys · JavaScript as the last choice · BiDi for console and network

## 30-second answer
WebDriver always works in **one context**: one window and one frame. To reach something in a frame or another tab, I switch there, and I must switch back. Shadow DOM is reached through the shadow root of its host. For uploads I send the file path to the `<input type="file">`, so no system dialog opens. Mouse work such as hover and drag uses the Actions class. JavaScript clicks are my last choice, because they succeed even when a real user could not click.

## Learn
### Frame and shadow DOM
{{code: interactions.py#frames}}

### Dialogs and windows
{{code: interactions.py#windows}}

### Upload, select, hover, drag
{{code: interactions.py#inputs}}

### Listen to the browser with BiDi
{{code: interactions.py#bidi}}

### Table of remedies
| Problem | Remedy |
|---|---|
| Captcha | Switch it off in the test environment, or use the provider's test key |
| One-time code | Test hook, API of a test mailbox, or a known TOTP secret |
| Download | Set the download folder in the options, wait until the file is complete, or fetch the link by HTTP |
| Canvas, charts | Check the data by API, or compare pictures with a tolerance |
| Date picker | Type into the field if possible, otherwise a small component |
| Basic authentication | Header or BiDi authentication handler, not in the URL |
| Endless scrolling | Scroll the last element into view, wait for more, stop at a limit |

## Interview questions
### How do you work with an iframe?
Wait with `frame_to_be_available_and_switch_to_it`, act, then `switch_to.default_content()`. For nested frames switch step by step. If an element "is there but cannot be found", a frame is the first suspicion.

### How do you handle several windows?
Remember `current_window_handle`, click, wait for `number_of_windows_to_be(2)`, switch to the new handle, check, close, switch **back**. After `close` the driver does not return by itself.

### Alert, confirm, prompt?
JavaScript dialogs. `switch_to.alert`, then `text`, `accept()`, `dismiss()`, `send_keys()`. While one is open, every other command raises `UnexpectedAlertPresentException`. A normal HTML dialog is **not** an alert.

### How do you upload a file without a file dialog?
`input.send_keys(absolute_path)`. If the input is hidden behind a styled button, the input itself still accepts it in most cases. On a grid the file must first be transferred with the file detector.

### How do you select in a dropdown that is not a `<select>`?
Click it, wait for the options, click the one with the text. The `Select` class works only with real `<select>` elements.

### What is the Actions class?
It builds a sequence of mouse and keyboard steps and sends them with `perform()`: move, click and hold, release, keys down and up, scrolling.

### When is `execute_script` right?
To read something that WebDriver does not offer, to scroll, or to set up a state. Not to click a covered button in a functional test, because this hides a defect.

### How do you reach elements in a shadow DOM?
`host.shadow_root.find_element(By.CSS_SELECTOR, …)`. Each level needs its own step, XPath does not work inside, and a **closed** root is not reachable, so talk to the developers.

### How do you test a file download?
Best: read the link, download by HTTP with the cookies of the session, check status, type, size and content. Through the browser only once, to prove the button works.

### How do you check broken links?
Collect all `href`, remove duplicates, send `HEAD` or `GET` requests in parallel, report status 400 and higher. No browser clicks needed.

### How do you test visual changes?
Take a screenshot at a fixed size, with fixed data, animations off, dynamic areas masked, and compare with an approved picture and a small tolerance. Review changes like code. Always in the same container, since fonts differ between systems.

## Traps
- Forgetting to switch back from a frame: everything afterwards fails with "no such element".
- `Keys.ENTER` on a button that needs a click handler.
- HTML5 drag and drop behaves differently per browser. Check the result, not the movement.
- Fixed coordinates.
- With BiDi switched on, dialogs were closed automatically in my run, and the test never saw them. The option `unhandled_prompt_behavior = "ignore"` leaves them open.

## Lead angle
Each item in the table of remedies is really a **testability** talk with developers: test keys, hooks, IDs, an API for state. Two hours of their work save the team weeks. Bring the numbers, not complaints.
