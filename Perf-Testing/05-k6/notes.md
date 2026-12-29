---
title: k6
priority: 2
jd: k6 / Locust / Gatling
---
## Keywords to say
JavaScript scripts, Go engine · virtual user · scenario · executor · arrival rate · threshold · check · tag · exit code · SharedArray · handleSummary · dropped iterations

## 30-second answer
**k6** is a load tool where tests are JavaScript files and the engine is written in Go, so one machine can hold thousands of virtual users. I like it for CI: scripts live in Git, **thresholds** turn a run into pass or fail through the exit code, and **arrival-rate executors** give an honest open model. **Checks** record whether answers were right, and do not fail the run by themselves. It drives protocols, with a separate browser module for real pages.

## Learn
### A complete script
{{code: shop.js}}

Run against the practice server (in the JMeter topic's folder), the `load` profile gave: 1,001 journeys at 50.0 a second, 0% failed, order p95 22 ms, all thresholds passed. The `stress` profile climbs to 300 a second, past the server's limit of 200 orders a second. Result: 4,132 journeys, **0% failed**, but order p95 1.54 s and p99 1.74 s, so thresholds are crossed: the run still goes to its end, and then k6 exits with code 99. It also reports 242 journeys that it could not start in time.

The lesson for the interview: an overloaded server often does not return errors, it **queues**. Whoever only watches the error rate sees green.

### Executors
| Executor | Model | Use |
|---|---|---|
| `shared-iterations` | N iterations shared by all users | A fixed amount of work |
| `per-vu-iterations` | Each user does N | Each user has their own data |
| `constant-vus` | Closed | Smoke, soak with a fixed population |
| `ramping-vus` | Closed | Classic ramp of users |
| `constant-arrival-rate` | **Open** | "500 a second for 30 minutes" |
| `ramping-arrival-rate` | **Open** | Stress, spike, breakpoint |

### Life cycle
**init** (imports, open files, once per user) → **setup** (once, may return data) → **default function** (repeats) → **teardown** (once). HTTP calls are not allowed in init.

### Useful commands
```bash
k6 run shop.js                              # run
k6 run -e PROFILE=load shop.js              # pass a variable, read as __ENV.PROFILE
k6 run --out json=result.json shop.js       # raw results
k6 run --summary-mode=full shop.js          # more detail at the end
```

### What changed in version 2
Old command names went away (`k6 login`, `pause`, `resume`, `scale`, `status`), the `externally-controlled` executor was removed, `--no-summary` became `--summary-mode=disabled`, and Redis moved from an experimental module to an extension. Check older scripts for these.

## Interview questions
### Why choose k6 over JMeter?
Scripts are code, so they can be reviewed, reused and merged. It uses far less memory per user, and thresholds and exit codes fit CI. JMeter is better when I need many protocols (JDBC, JMS, FTP), a GUI for non-programmers, or an existing library of plans. I choose by team and protocol, not by fashion.

### Does a crossed threshold stop the test?
No. The run goes to its end, and only the exit code (99) says "failed". To stop early, set it for that threshold: `{ threshold: 'rate<0.01', abortOnFail: true, delayAbortEval: '10s' }`. Tried with an 8-second test against a dead address: without it 8 seconds, with it (and a delay of 1 second) 3 seconds, and both times exit code 99. Useful in stress tests, so that a system that is already down is not hit any longer. For a normal load test I let it finish, because I want the full data.

### Difference between a check and a threshold?
A check is an assertion on one response, counted as a rate, and the test continues. A threshold is a rule on a metric for the whole run, and it decides pass or fail. To make failed checks fail the run, add a threshold on `checks`.

### Which executor would you use for 500 requests a second?
`constant-arrival-rate` with `rate: 500`. I set `preAllocatedVUs` from Little's Law: 500 × 0.3 s = 150, plus room, and `maxVUs` higher. If the server slows, k6 adds users to keep the rate.

### What are dropped iterations?
Iterations that should have started, but no free virtual user was available. Either `maxVUs` is too low, or the system is too slow for the rate. I treat any dropped iterations as a finding, because the planned load was not delivered.

### How do you handle correlation and test data?
Read the value from the response, for example `r.json('token')`, and pass it on. Data comes from a CSV or JSON file through `SharedArray`, so that it is held in memory once. For unique data I use the scenario's iteration number as an index.

### How do you use k6 in a pipeline?
A short run on each merge, thresholds for error rate and p95 of the key requests, and a non-zero exit code stops the pipeline. Results also go to a time-series store, so that trends are visible. Limits are compared with a baseline from the same runner type.

### Can k6 test the browser experience?
Yes, with the browser module, which drives Chromium and records web vitals such as largest contentful paint. I run one or two browser users beside a protocol-level load, so the page is measured while the backend is busy. Browsers are heavy, so they do not generate the load.

### How do you run k6 at large scale?
First check whether one machine is enough, since tens of thousands of requests a second are often possible. Then use the Kubernetes operator, which splits the test between pods, or the cloud service. Results must be combined from raw metrics or histograms.

### How do you group dynamic URLs?
Set a `name` tag, as in the script above. Without it `/orders/1` and `/orders/2` become separate metrics, results are unreadable, and memory grows.

### Is k6 single-threaded? Can I use Node packages?
The engine is Go and uses all cores. Each virtual user has its own JavaScript runtime, which is not Node, so packages that need Node functions do not work. Pure JavaScript can be bundled.

## Traps
- Believing that a failed check fails the build.
- `sleep()` inside an arrival-rate scenario, which only wastes users.
- Loading a big file in each user without `SharedArray`.
- Forgetting to look at dropped iterations.

## Lead angle
Give teams one shared script library with profiles (`smoke`, `load`, `stress`) and default thresholds. A team then adds its own endpoints in twenty lines, and every service is tested in the same way.
