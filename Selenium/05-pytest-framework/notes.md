---
title: A framework with pytest
priority: 1
jd: Selenium, pytest, Automation framework design
---
## Keywords to say
layers: tests, flows, pages, driver, data · driver fixture with cleanup · options from the command line · local or remote by one setting · screenshot, page source and console on failure · log in by API · parallel with xdist · smoke marker · reports · configuration by environment

## 30-second answer
My framework has **layers**. Tests describe behaviour. Page objects and API clients describe the application. Fixtures build and clean up: the driver, users and data. One setting decides whether the browser runs **locally or on a grid**. When a test fails, a hook saves the screenshot, page source and URL, so nobody has to run it again. Tests are independent, so `pytest -n 8` simply works. I start small, with one journey through all layers in the pipeline, and grow from there.

## Learn
{{diagram: layers}}

### conftest.py: driver, options and evidence
{{code: conftest.py#driver}}

{{code: conftest.py#evidence}}

### The tests
{{code: test_shop_ui.py#tests}}

### Run it
```bash
pytest                                        # Chrome without a window
pytest --with-window -k login                    # watch it
pytest -n 4 -m smoke                          # four browsers at once
pytest --grid-url http://grid:4444            # the same tests on a grid
```

## Interview questions
### Explain your framework.
Follow the path of one test: "The test asks for `products_page`. The fixture creates a user by API, opens a browser and sets the cookie. The page object does the actions with waits. The test asserts. On failure the hook attaches evidence. In the pipeline it runs on four workers and reports to Allure." Then say one decision you would make differently today.

### Why log in by API in most tests?
The login page is tested by three tests of its own. All others only need to **be** logged in. This saves seconds per test, and a broken login does not make 300 tests red.

### How do you run tests in parallel?
xdist starts several processes. The conditions: own driver per test, own data per test, no fixed names, no order. Then find the limit of the machine, about one browser per core, and the limit of the test environment.

### One driver per test or per session?
Per test by default: clean cookies, clean state, independent. A shared browser saves one or two seconds per test and costs hours of debugging. Compromise: the browser stays open, each test gets a new session or clean cookies.

### How do you handle test data?
Created by API at the start of the test with unique names, removed afterwards or by a nightly job. No fixed "testuser1", which two workers then change at the same time.

### Where do environment settings come from?
From defaults in the code, overwritten by a file per environment, overwritten by environment variables. Secrets only from the secret store of the pipeline. Show the settings used at the top of the report, without secrets.

### How do you do cross-browser testing without tripling the time?
Everything on one browser at each merge, the smoke set on the others, all browsers nightly. Choose by usage numbers of your customers, not by a wish for completeness.

### What do you attach to a failed test?
Screenshot, page source, URL, console errors, time, build version, user ID, and the request ID of the last failed call. The aim: a developer understands the failure without asking me.

### How do you check that the framework itself is right?
Unit tests for helpers, a test that must fail (to see the evidence), type checks, linting, and a small demo application like the one used here.

### How do you test different languages (i18n)?
Same tests with a language setting, locators independent of text, plus a check for missing keys, cut texts through a **pseudo-language** with longer words, and formats of dates and numbers.

## Traps
- `driver` as a global variable: parallel runs are impossible.
- Reporting a screenshot after `quit()`: too late. The hook must run before the cleanup.
- 2,000 UI tests because "we automate everything".
- A framework so general that only its author can use it.

## Lead angle
Interviewers want decisions, not a list of tools. For each part say the alternative and why you did not take it: "We use plain pytest rather than BDD, because no business person read the feature files."
