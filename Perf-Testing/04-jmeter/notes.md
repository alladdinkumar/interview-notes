---
title: JMeter
priority: 1
jd: JMeter
---
## Keywords to say
thread group · sampler · listener · timer · correlation · parameterisation · CSV Data Set · JSON extractor · assertion · non-GUI mode · distributed testing · JSR223 and Groovy · JTL file · HTML report · properties

## 30-second answer
**JMeter** is an open-source Java tool that sends protocol-level requests with threads as virtual users. It is **not a browser**: it does not run JavaScript or draw pages. I build a plan with parameters, **correlate** dynamic values such as tokens, assert on content, and control the rate with timers. The GUI is only for building and debugging. Real tests run from the **command line**, on several machines if one is not enough.

## Learn
### Order inside a test plan
{{diagram: plan}}

Execution order for each sampler: **configuration elements → pre-processors → timers → sampler → post-processors → assertions → listeners**. Scope is by position in the tree: an element applies to its parent and everything below it.

### Practise with a real plan
This topic's folder has `practice_server.py`, `shop.jmx` and `users.csv`. The plan logs in, takes the token, places orders, checks the reply, and holds a target rate.

```bash
python practice_server.py 8000                                   # window 1
jmeter -n -t shop.jmx -l result.jtl -e -o report -Jduration=30   # window 2
```

| Run | Users | Target | Achieved | Average | Errors |
|---|---:|---:|---:|---:|---:|
| Normal | 20 | 50/s | 51/s | 23 ms | 0% |
| Pushed | 40 | 1,000/s | **191/s** | 188 ms | 0% |

The second run asked for five times more than the server can do. Throughput stopped at about 191 a second and the time rose to about 200 ms: a saturated pool. Little's Law agrees: 40 users ÷ 0.208 s = 192.

{{code: practice_server.py}}

### Command line options
| Option | Meaning |
|---|---|
| `-n` | No GUI |
| `-t plan.jmx` | Test plan |
| `-l result.jtl` | Results file |
| `-e -o folder` | HTML report into an empty folder |
| `-Jname=value` | Property, read with `${__P(name,default)}` |
| `-Gname=value` | Property sent to remote servers too |
| `-R host1,host2` | Run on these remote servers |
| `-g result.jtl -o folder` | Report from an old result |

### Correlation in three steps
1. Find the dynamic value: record twice and compare.
2. Extract it from the earlier response: JSON extractor for JSON, CSS selector for HTML, regular expression for the rest. Always set a visible default such as `TOKEN_NOT_FOUND`.
3. Use `${token}` in the next request, and assert that it works.

### Timers
| Timer | Behaviour |
|---|---|
| Constant | Fixed pause |
| Uniform random | Any value in a range, all equally likely |
| Gaussian random | Around a middle value, bell shape |
| Poisson random | Around a middle value, copies independent arrivals |
| Constant or Precise Throughput | Holds a target rate |
| Synchronizing | Rendezvous: releases N threads together |

### Distributed testing
{{diagram: distributed}}

Each worker runs the **complete** plan, so 3 workers with 200 threads make 600 users. CSV files must exist on every worker, with different data.

## Interview questions
### Is JMeter a browser?
No. It sends requests as a browser would, but does not run JavaScript, apply styles or draw. So it measures server and network time, not what the user sees. For that I add a browser tool such as Playwright, Lighthouse or the k6 browser module, with one or two users.

### What are the main elements of a test plan?
Thread groups (who and how many), samplers (requests), logic controllers (order and conditions), configuration elements (defaults, CSV, cookies, headers), pre- and post-processors, assertions, timers and listeners.

### Explain threads, ramp-up and loop count.
Threads are virtual users. Ramp-up is the time to start them all: 100 threads in 50 s start 2 a second. Loop count is how often each repeats. Requests = threads × loops × samplers. For duration tests I set the loop to infinite and use the scheduler.

### Why run in non-GUI mode?
The GUI draws every update and keeps results in memory, which steals CPU and memory from the load and can crash the test. Command-line runs are stable, repeatable and fit CI. During the test I use no listeners such as View Results Tree, only the JTL file.

### What is correlation? How do you do it?
Taking a value created by the server in one response and sending it in the next, such as a session ID, CSRF token or order ID. Steps as above. The proof that it works is an assertion on the final business result, not status 200.

### Correlation versus parameterisation?
Correlation handles data **from the server**. Parameterisation supplies **my own** varied input, from CSV or functions, so that caches and locks behave as in real life.

### How do you parameterise a test?
CSV Data Set Config with a sharing mode: all threads, one group or one thread. I choose whether to restart at the end of the file or stop the thread. For unique values I use functions such as `${__UUID}` or `${__threadNum}`. Environment settings are properties, so that the same plan runs anywhere.

### What is the difference between a variable and a property?
A variable belongs to one thread, written `${name}`. A property is global for the JMeter process, read with `${__P(name)}`. To pass a value from one thread group to another, a property is needed.

### How do you handle cookies and sessions?
The HTTP Cookie Manager stores and sends cookies for each thread. I choose whether to clear them on each iteration, which decides between a new and a returning visitor. The Cache Manager copies the browser cache.

### How does JMeter distributed testing work?
A controller sends the plan to workers running `jmeter-server`, which create the load and send back results. Requirements: same JMeter and Java versions, open ports, certificate for the connection or a private network, data files on each worker. Many teams now prefer independent containers that each write a JTL, merged afterwards, because the controller itself can become the limit.

### How many threads can one machine run?
It depends on script, response size and memory, often 500 to 2,000. I find it by test: raise threads until generator CPU passes about 70%, garbage collection grows, or the achieved rate stops following. Then I stay below, and add machines.

### How do you make JMeter itself more efficient?
Command line, no heavy listeners, JSR223 with Groovy and compiled-script caching, few regular expressions on big responses, simple CSV results, enough heap, and one responsibility for each machine.

### BeanShell or JSR223?
JSR223 with Groovy. It is compiled and cached, so it is much faster. BeanShell is interpreted and slows the generator under load. In Groovy scripts I use `vars.get("token")` and not `${token}` inside the code, because substitution breaks caching.

### How do you debug a failing sampler?
One thread, View Results Tree, and compare request and response with the browser's network tab. A Debug Sampler shows variables. Then the usual list: missing header, wrong content type, value not extracted, cookie, encoding.

### Which assertions do you use?
Response assertion on text that proves the business result, JSON assertion for a field, size and duration where useful. Not too many, since each costs CPU. Status 200 alone is weak, because error pages often return 200.

### How do you reach a fixed throughput?
Precise Throughput Timer or Constant Throughput Timer, with enough threads: rate × response time, plus room. They can only **slow down** threads. They cannot create missing ones. For an open model, there is the Open Model Thread Group, with a schedule such as `rate(0/sec) random_arrivals(1 min) rate(50/sec) random_arrivals(10 min) rate(50/sec)`. It is marked experimental.

### How do you record a script?
HTTP(S) Test Script Recorder acts as a proxy. The browser or phone sends traffic through it, and JMeter's certificate must be trusted for HTTPS. Then I remove images and third-party calls, add correlation and parameters. For APIs it is cleaner to build from the OpenAPI file or a cURL command.

### How do you test a database with JMeter?
Put the JDBC driver into `lib`, add a JDBC Connection Configuration with a pool, and a JDBC Request that refers to the pool name. It is useful for a query in isolation, but the API test shows the real mix.

### Can JMeter run Selenium?
Yes, with the WebDriver sampler plugin. One browser needs a core and hundreds of megabytes, so it is for a few users who measure page experience, never to create load.

### How do you use JMeter in CI?
Command line in a container, properties for environment and load, JTL and HTML report as artefacts. JMeter does not fail the build on slow responses by itself. So I check the JTL with a small script, the Jenkins performance plugin, or Taurus with pass and fail rules.

### What does the JTL file contain?
One row per sample: timestamp, elapsed, label, response code, success, bytes, thread counts, latency and connect time. From it I can compute any percentile again, or compare two runs.

### Difference between latency, connect time and elapsed time?
Connect is the time to open the connection, including TLS. Latency is the time until the first byte. Elapsed is until the last byte. High connect suggests network or no keep-alive. A big gap between latency and elapsed suggests large responses.

### Which logic controllers have you used?
Once Only for login, Transaction to group requests into one business step, Throughput to give a percentage mix, If, Loop, and Module to reuse fragments. Test fragments with Include make plans modular.

### JMeter or a code-based tool, such as k6 or Gatling?
JMeter: many protocols, GUI, large community. Code-based: easier to review and merge, lighter per user, thresholds built in. For a JMeter team I keep plans short and modular, with properties and version control, because XML differences are hard to review.

## Traps
- Running the load from the GUI.
- `${variable}` inside Groovy code.
- Every thread using the same CSV row.
- No default value in extractors, which hides a failed correlation.
- Believing the achieved rate without comparing it with the plan.

## Lead angle
Set a team standard: names with numbers (`01 Login`), all settings as properties, one assertion on the business result, results as files, and the same dashboard for each run. A plan that only its author can run is not an asset.
