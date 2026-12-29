---
title: Selenium Grid and parallel runs
priority: 2
jd: Selenium, Docker / containers
---
## Keywords to say
router, distributor, session queue, session map, node, event bus · standalone, hub and node, distributed · capabilities match · Docker images per browser · one session per core · autoscaling by queue length · video · cloud providers · `RemoteWebDriver`

## 30-second answer
Grid lets tests run in browsers on **other machines**. The test uses a remote driver with the address of the grid and the wanted browser. The **router** receives the request, a new session goes into a **queue**, the **distributor** finds a **node** with a free slot and matching capabilities, and from then on the router sends each command to that node. I run it with Docker or Kubernetes, and scale the nodes by the length of the queue. Parallel only helps when tests are independent and the test environment can take the load.

## Learn
{{diagram: grid}}

### The parts
| Part | Task |
|---|---|
| Router | The single entry, sends each request to the right place |
| New session queue | Holds waiting requests, with a timeout |
| Distributor | Knows all nodes and slots, places new sessions |
| Session map | Session ID → node |
| Node | Runs the browsers |
| Event bus | Messages between the parts |

### Three ways to start
```bash
java -jar selenium-server.jar standalone               # everything in one process
java -jar selenium-server.jar hub                      # and on other machines:
java -jar selenium-server.jar node --hub http://hub:4444
```

### With Docker
{{code: compose.yaml}}

`shm_size` matters: Chrome uses shared memory, and with the default of 64 MB tabs crash.

### Is it healthy?
`GET /status` shows whether the grid is ready and which slots are taken. The page `/ui` shows sessions and the queue.

## Interview questions
### What is the difference between a hub and a node?
The hub contains router, distributor, queue and session map. Nodes run browsers. In Grid 4 these parts can also run separately for very large installations.

### How does the grid choose a node?
It compares the wanted capabilities, such as browser, version and platform, with those of each free slot. If nothing fits, the request waits in the queue until the timeout.

### How many sessions per node?
About one per CPU core and 1 GB of memory per Chrome as a start. Then measure: if the time per test rises with more sessions, the machine is full.

### Parallel with 10 workers is only 4 times faster. Why?
The slowest test sets the minimum, tests are not spread evenly, start-up costs repeat, nodes are full, or the **application** has become the bottleneck. Look at CPU of the nodes, response times of the application and time in the queue.

### Own grid or a cloud provider?
Own: cheaper for constant load, inside the network, no real devices, needs care. Provider: many browsers and real devices, no maintenance, cost per parallel session, data leaves the company. Often both: own grid for each merge, provider for a weekly matrix.

### How do you debug a test that fails only on the grid?
Compare window size, language, time zone, browser version and screen scale first. Then video of the session, console log and network. Run it against the same container image locally. Files for upload must be sent to the node: `driver.file_detector = LocalFileDetector()`.

### How do you run the grid on Kubernetes?
The official Helm chart, with an autoscaler that watches the **session queue** and starts a browser pod for each waiting request. Set a drain time, so that a pod finishes its session before it stops.

### Do you need a grid at all?
Not always. Several CI jobs in containers, each running a part of the suite with local browsers (**sharding**), are simpler. A grid pays off when several teams share many browsers.

## Traps
- A grid that can be reached from the internet: anybody can control a browser inside your network.
- Sessions that stay open after an aborted job: set session timeouts.
- `latest` as image tag: one morning all tests fail because of a new browser.

## Lead angle
Before buying more parallel capacity, I look at what the time consists of. In many suites 60% is set-up through the UI. Moving that to the API is free and makes each test more stable, while a bigger grid only runs the waste side by side.
