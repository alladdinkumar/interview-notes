---
title: Parallel runs, retries and traces
priority: 1
jd: Playwright, CI/CD, Flaky tests / reliability of suites
---
## Keywords to say
worker = own process and browser · files in parallel, `fullyParallel` for tests · sharding over machines · merge reports · retry = new worker · flaky is not passed · trace: actions, DOM, network, console · `on-first-retry` · fixed container image · test locks

## 30-second answer
Playwright Test runs **workers**, each an own process with its own browser, and **shards** split the suite over several machines in the pipeline. Conditions are the same as everywhere: tests without order and without shared data. When a test fails and passes on the retry, it is reported as **flaky** and not as passed, and I treat it as work to do. For analysis I open the **trace**: a recording with each action, the DOM before and after, network and console. That often replaces reproducing the problem.

## Learn
### Record a trace
{{code: tracing.py#trace}}

Open it with `playwright show-trace trace.zip`, or on trace.playwright.dev, where the file stays in the browser.

### Which trace setting?
| Setting | Meaning |
|---|---|
| `on-first-retry` | normal run without cost, recording when it is needed |
| `retain-on-failure` | records always, keeps only failures. Finds problems that never appear twice |
| `on` | only locally, large files |

### In the pipeline
```yaml
strategy:
  fail-fast: false
  matrix: {shard: [1, 2, 3, 4]}
steps:
  - run: npx playwright test --shard=${{ matrix.shard }}/4 --reporter=blob
  - uses: actions/upload-artifact@v7
    if: ${{ !cancelled() }}
    with: {name: "blob-${{ matrix.shard }}", path: blob-report}
# a last job downloads all parts and runs: npx playwright merge-reports --reporter=html
```
For pytest: `pytest -n 4 --tracing retain-on-failure`, with `pytest-split` or folders per job as shards.

## Interview questions
### What is the difference between workers and shards?
Workers are processes on **one** machine. Shards are parts of the suite on **several** machines. Four shards with four workers run 16 tests at once.

### What runs in parallel by default?
In Playwright Test: files in parallel, tests inside a file one after another in the same worker. `fullyParallel: true` also splits inside files, and makes shards more even.

### What happens after a failure?
The worker is thrown away and a new one starts, so a broken state does not spread. `beforeAll` therefore runs again, and that surprises people who created data there.

### How many workers?
Start with half of the CPU cores and measure. If single tests get slower with more workers, the machine or the test environment is full.

### Are retries good or bad?
Good for keeping the pipeline usable and for collecting traces, bad as a cure. Two retries in the pipeline, none locally. A weekly look at the list of flaky tests, each with an owner.

### Two tests must not run at the same time, because they change one global setting. What do you do?
First choice: a tenant or user per test, so the setting is no longer shared. Otherwise put them in one serial group, or use a **test lock** (since 1.63), which keeps other tests with the same lock waiting.

### How do you analyse a failure that happens only in the pipeline?
Trace first. Then compare: CPU (the pipeline is slower), window size, fonts, time zone, language, data. Reproduce with the same container image and limited CPU. Repeat 50 times: `--repeat-each=50`.

### How do you keep the pipeline under ten minutes?
Shards, prepare by API, one browser at merge and the others at night, cache for packages, and remove tests that a lower level already covers.

### Which reports do you use?
HTML for people, JUnit for the pipeline's test view, blob for merging shards. Plus the history of results over time, since a single report cannot show flakiness.

## Traps
- Traces contain cookies, tokens and customer data: limit access and storage time.
- `test.describe.serial` as a habit. One failure skips the rest.
- Hiding slow tests behind more shards.

## Lead angle
"Time until we know why" is my favourite metric for a UI suite. With traces it went from hours to minutes in most teams that I have read about, but measure your own: note for ten failures how long the analysis took, before and after.
