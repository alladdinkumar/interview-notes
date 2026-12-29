---
title: pytest
priority: 1
jd: pytest, Python, Automation framework design
---
## Keywords to say
plain `assert`, rewritten by pytest · fixture: setup, yield, cleanup · scope function, class, module, package, session · `conftest.py` · parametrise · markers · monkeypatch · `tmp_path`, `capsys` · factory fixture · xdist: `-n auto`, `--dist loadscope` · hooks and plugins

## 30-second answer
pytest finds `test_*.py` files, runs functions called `test_*` and uses plain `assert` with detailed failure output. Its core is the **fixture**: a test names what it needs as a parameter, and pytest builds it, shares it within its **scope** and cleans up after the `yield`. Shared fixtures live in `conftest.py`. `parametrize` turns one test into many cases, markers select groups, and pytest-xdist runs in parallel. In parallel each worker has its **own session**, so "once per session" becomes once per worker.

## Learn
### Fixtures
{{code: test_shop.py#fixtures}}

### Tests with data
{{code: test_shop.py#params}}

### Replace something for one test
{{code: test_shop.py#patch}}

### Scopes
| Scope | Created | Good for |
|---|---|---|
| `function` | for each test (default) | everything with state |
| `class`, `module`, `package` | once per group | expensive, read only |
| `session` | once per run or per worker | server, browser process, login token |

A wide fixture cannot use a narrower one: `session` asking for `function` gives a `ScopeMismatch`.

### Useful options
| Command | Effect |
|---|---|
| `pytest -k "login and not slow"` | select by name |
| `pytest -m smoke` | select by marker |
| `pytest -x --lf` | stop at the first failure, only the last failed ones |
| `pytest --durations=10` | the ten slowest |
| `pytest -n auto --dist loadscope` | parallel, keep modules and classes together |
| `pytest --setup-show` | show when fixtures start and end |
| `pytest -p no:randomly` | switch a plugin off |
| `pytest --collect-only -q` | list without running |

### A hook: attach something on failure
```python
# conftest.py
@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if report.when == "call" and report.failed and "page" in item.funcargs:
        item.funcargs["page"].screenshot(path=f"reports/{item.name}.png")
    return report
```

## Interview questions
### pytest or unittest?
pytest: plain functions, simple assert, fixtures with scopes, parametrisation, many plugins. unittest: in the standard library, classes with `setUp` and `tearDown`. pytest also runs unittest classes, so a move can happen step by step.

### Fixture or setup method?
A fixture is requested by name, can be combined, has a scope and is built only if somebody needs it. `setup_method` runs for all tests of the class, needed or not.

### What is `conftest.py`?
A file with fixtures and hooks for its directory and everything below. It is found automatically and is never imported by hand. Several levels are possible, and the nearest one wins.

### `yield` or `addfinalizer`?
Both clean up. `yield` is easier to read. `addfinalizer` is useful when several things are created one after the other and one of them can fail: whatever was registered is cleaned up.

### How do you share data between tests?
Best: not at all. Each test makes its own data by a fixture or an API call. Expensive read-only data comes from a session fixture.

### A session fixture runs four times with `-n 4`. Why, and what can you do?
Each worker is its own process with its own session. If it really must happen once, protect it with a file lock and store the result in a shared temporary directory, or do it before pytest starts.

### `skip`, `skipif` and `xfail`?
`skip`: do not run. `skipif`: depending on a condition such as the platform. `xfail`: runs, and is expected to fail, for a known defect. With `strict=True` an unexpected pass becomes a failure, so you notice when the defect is fixed.

### How do you parametrise a fixture?
`@pytest.fixture(params=["chrome", "firefox"])` and `request.param`. Every test that uses it runs once per value. With `indirect=True` the values come from `parametrize` at the test.

### `monkeypatch` or `mock`?
`monkeypatch` changes attributes, environment variables and dict entries, and restores them. `unittest.mock` creates stand-ins that record calls. Patch the name **where it is used**, `shop.pay`, not where it was defined.

### How do you handle flaky tests?
Find the cause: time, order, shared data, network. `pytest-rerunfailures` only as a temporary, visible measure with a ticket. Run in random order and repeat the test 50 times to prove the fix.

### What does `assert` rewriting mean?
pytest changes the bytecode of test modules while importing, so a failing `assert a == b` shows both values and the difference. Helper modules need `pytest.register_assert_rewrite`.

### How do you structure a large suite?
By product area and level, not by tester. Fixtures close to their use, markers registered and checked with `--strict-markers`, API clients and pages as normal Python packages outside `tests/`.

### How do you compare floats?
`assert total == pytest.approx(0.3)`. It also works for lists and dicts.

### Which plugins do you use?
xdist (parallel), randomly (order), timeout, rerunfailures, cov (coverage), html or allure (report), playwright or selenium, asyncio.

## Traps
- `autouse=True` for expensive things: every test pays.
- `assert (x, "message")`: a tuple is always true.
- Catching the exception in the test, with nothing after it. Use `with pytest.raises(ValueError, match="…")`, and only **one** line in the block.
- Two test files with the same name in directories without `__init__.py` clash, unless `--import-mode=importlib` is set.

## Lead angle
I watch three numbers of a suite: total time, rate of failures that were not product defects, and time until somebody understands a failure. `--durations` in each pipeline run shows the first. Usually ten tests use half of the time.
