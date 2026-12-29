---
title: Load testing platform
priority: 1
jd: Performance / load testing, k6 / Locust / Gatling, Kubernetes, AWS
---
## Keywords to say
control plane, data plane · controller divides, generators create · start together, by plan · open model · no coordinated omission · stream histograms, not raw values · generator health · abort automatically · quota, approval for production · comparison with baseline · on demand, spot instances

## 30-second answer
Teams start a test through an **API or the pipeline**. The **controller** checks rights and limits, calculates the number of generators, and starts them, for example as Kubernetes jobs. Each gets its **share** of the rate and all start at the same agreed time. They work by the **open model**, so a slow system does not slow down the load. Every second they send **histograms**, which can be added, never averages. A **watchdog** stops the test if the target system or the generator itself is in trouble. In the end the platform compares with the baseline and reports pass or fail.

## Learn
### Requirements and numbers
50 teams, 200 tests a day, up to 1 million requests per second, from several regions. Results live, stored for a year. With 5,000 requests per second and generator: 200 generators for the largest test. Results: 200 × 1 histogram per second and endpoint, small compared with 1 million raw values.

### Draw it
{{diagram: loadplatform}}

1. **User, pipeline → API.** "Test as code, from Git."
2. **Controller.** "Checks quota and target, divides, gives the start time."
3. **Generators.** "Only here is much power needed, they exist only during the test."
4. **Target system.** "Grey and dashed: it does not belong to us."
5. **Metrics.** "Histograms, merged."
6. **Watchdog.** "The dashed line back to the controller: stop."
7. **Report.** "Comparison with the last good run."

### The core in code
{{code: platform.py#divide}}

{{code: platform.py#merge}}

{{code: platform.py#watchdog}}

## Interview questions
### How do you divide the load evenly?
Rate divided by the number of generators, the rest to the first ones. Test data divided as well, so that no two use the same account. If a generator fails: redistribute or mark the test as invalid. Never carry on silently.

### How do all start at the same time?
Controller waits until all report ready, then sends a time some seconds in the future. Clocks through NTP are accurate enough.

### Open or closed model?
Open: new requests at a fixed rate, whatever the answers do. That is how real users behave. Closed: a fixed number of virtual users wait for answers, so the load falls when the system slows, and results look better than they are.

### What is coordinated omission?
The tool waits for a slow answer and does not send what was planned meanwhile. These waits are missing from the statistics. Therefore measure from the **planned** start time.

### Why histograms and not raw data?
1 million values per second are too many, and percentiles of percentiles are wrong. HDR histograms are small, exact to about 1 per cent, and can be added. Store raw data only for errors and a small sample.

### How do you know that the generator is not the bottleneck?
Watch CPU below 70 per cent, network, open ports, and the difference between planned and real sending time. If it is too large, the test is invalid. Check beforehand against a very simple target.

### How do you protect production?
List of permitted targets, approval, maximum rate per team, gradual increase, watchdog with an automatic stop, mark on each request (header), a big red button. This also prevents misuse of the platform as an attack tool.

### How do you handle several tests at once?
Queue and quota per team, separate namespaces, and a lock per target system. Otherwise two tests disturb each other and both results are worthless.

### How do you keep costs low?
Generators only during the test, spot instances with substitutes, arm64, idle environments switched off automatically, cost shown per test.

### How do you compare with a baseline?
Same environment, same test version, several runs. Compare distributions, not one number, and take noise into account: fail only if the difference is larger than the usual variation.

### How would you test the platform itself?
A target with **known** behaviour: fixed 50 ms, 1 per cent errors, a pause of 2 seconds after 30 s. Does the report show exactly that? Kill a generator, delay the controller, break off the metrics connection, stop the test in the middle: does everything really stop?

## Traps
- Results collected through the same network that is under load.
- One huge generator instead of many.
- Platform without an owner for the scripts: after six months nobody can start them.

## Lead angle
Offer it as a product: a template that works in ten minutes, sensible default limits, results as a comment in the pull request. The measure of success is how many teams test without your help.
