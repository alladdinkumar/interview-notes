---
title: Playwright with pytest
priority: 1
jd: Playwright, pytest, Automation framework design
---
## Keywords to say
`page`, `context`, `browser` fixtures · `browser_context_args` · `storage_state`: log in once · page objects with locators in the constructor · own fixture per role · `--tracing retain-on-failure` · `--browser`, `--headed` · test data by API · new context for each test

## 30-second answer
The plugin `pytest-playwright` gives me the fixtures `browser`, `context` and `page`, and each test gets a **new context**. I override `browser_context_args` for the base address, language and size. I log in **once per worker** by API, save the **storage state** and start every context with it, so tests begin logged in without using the form. Page objects hold locators, and tests receive them as fixtures. On a failure the plugin keeps a trace, a screenshot and a video.

## Learn
### conftest.py
{{code: conftest.py#fixtures}}

### The page object
{{code: shop_page.py#page}}

No waits are needed here: locators and `expect` wait by themselves.

### The tests
{{code: test_shop.py#tests}}

### Options of the plugin
| Option | Effect |
|---|---|
| `--headed --slowmo 300` | watch it, slowly |
| `--browser firefox --browser webkit` | run for each of them |
| `--browser-channel chrome` | the installed Chrome |
| `--device "iPhone 15"` | imitate a device |
| `--tracing retain-on-failure` | keep the trace of failed tests |
| `--video retain-on-failure --screenshot only-on-failure` | more evidence |
| `-n 4` | parallel, with xdist |

## Interview questions
### How do you avoid logging in for each test?
Log in once by API, call `context.storage_state()`, and give the result to new contexts. It holds cookies, local storage and, if asked, IndexedDB. One state per role. Keep the file out of Git, since it is a valid login.

### What if the token expires during the run?
Create it per worker at the start, with a lifetime longer than the run, or refresh it in the fixture when it is close to its end.

### When do you use one login per worker and one user per worker?
If tests change data of the account, such as the cart or settings, each worker needs its **own user**. Otherwise they disturb each other. The worker number is in the fixture `worker_id` of xdist.

### Page objects in Playwright: still useful?
Yes, for names and reuse, but they get thinner, because no waiting code is needed. Locators are created in the constructor, as they are only descriptions.

### May a page object contain `expect`?
Assertions about state, such as "the cart is loaded", are fine as they are also waits. The business result belongs in the test.

### How do you debug a failing test?
Locally `--headed` with `PWDEBUG=1`, which opens the Inspector, or `page.pause()`. From the pipeline: open the **trace**, which shows each action with the DOM before and after, network and console.

### What does codegen do?
`playwright codegen <url>` records clicks as code with good locators. Useful for learning and for finding a locator. The result is raw material: no structure, few assertions.

### How do you test accessibility?
`get_by_role` finds a part automatically. In addition run axe on each important page and compare the ARIA snapshot. Tools find about a third to a half of the problems, so the keyboard and a screen reader are still needed.

## Traps
- One saved login that all parallel tests use to change data.
- A `page` fixture with session scope: state moves from test to test.
- Page objects that open the page in the constructor.

## Lead angle
A good first milestone for a new framework: one test, green in the pipeline, with trace on failure, in the first week. Everybody then sees the entire path. The 50 tests afterwards are the easy part.
