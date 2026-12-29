# Plan: interview notes website

How this site gets built, one step at a time, and why each step is there.
What is finished is tracked in [PROGRESS.md](PROGRESS.md).

## 1. What this is

**Goal:** one place to learn and revise everything a QA lead with a performance-testing focus is asked in
interviews, readable on any device and as PDFs, where new folders and notes can be added from any device.

**Why:** the day planner (`interview-prep`) says *what* to study each day and lists questions. It has no answers and
no notes. This site is the material itself.

**What makes it a success**

- Open any topic and be ready to talk about it in ten minutes: the keywords, a 30-second answer, then the detail.
- Every question has a full answer written the way it would be said out loud.
- The order of study comes from real job descriptions, not from guesswork.
- Any page can be opened as a PDF.
- A new folder or note can be added from a phone or a borrowed laptop.

**What it must not become**

- A list of links, or questions without answers.
- Code that was never run. Every coding and LLD solution is compiled and tested.
- A leak. The repository is public, so no company names from the job search, no resume text, nothing from work.

## 2. What the job descriptions say

91 saved roles were counted (80 with the full text). `tools/jd_topics.py` repeats the count and publishes totals only.

| Group | Asked for in |
|---|---|
| Python | 93% of roles |
| CI/CD, defect analysis | 84% |
| API testing | 76% |
| Leadership, test design | 73% |
| Automation framework design | 70% |
| Test strategy | 64% |
| Performance testing | 59% |
| Data structures and algorithms, Git | 49% |
| AI coding assistants | 48% |
| Selenium 44%, Java 42%, Playwright 37%, Docker 37%, AWS 37%, Kubernetes 36%, security 36% | about 40% |
| SQL, networking, quality metrics, Linux, microservices, GenAI/LLM | about 33% |
| Agentic AI 25%, resilience 23%, prompts 21%, MCP 14%, LLM evaluation 14%, RAG 10% | rising |

**What follows from it**

- API testing, CI/CD, SQL and AI each get their own folder. They were not in the first folder list.
- Writing order follows demand: QA lead, performance, AI, API, CI/CD, Python coding, then the rest.
- Each topic carries a priority: **P1** learn first, **P2** learn next, **P3** learn if there is time.

## 3. How it is built

**Approach chosen:** Markdown files in folders, a small Python program that turns them into web pages and PDFs, and
GitHub Actions that publishes them. This is how the planner already works.

**Approaches not chosen**

- *Putting the notes inside the planner repository.* Its tests block publishing, so one bad note could stop the planner.
- *A ready-made documentation tool.* It gives pages, but not PDFs per topic or adding folders from a phone.

**Rules that apply to every step**

- One folder per topic: `Section/NN-topic/notes.md`. Any other `.md` in a folder is an extra note and is published too.
- Code lives in real source files beside the note. The page pulls it from there, so the printed code is the tested code.
- **Every `notes.md` has a `notes.pdf` beside it.** The Markdown is what gets edited, the PDF is what gets read. The PDF is
  always made from the Markdown, never edited by hand, and only the ones whose Markdown changed are made again. After an
  edit from a phone, GitHub makes the new PDF and saves it to the repository.
- The generator writes only PDFs into a notes folder, never Markdown, so personal notes cannot be overwritten.
- Pages are readable without JavaScript. PDFs always show the answers.
- Study first, decoration second: readable on a phone, light and dark.

**What a topic note contains**

| Part | Purpose |
|---|---|
| Keywords to say | The words the interviewer is listening for |
| 30-second answer | What to say first |
| Learn | The explanation, with examples, tables and diagrams |
| Interview questions | Question, full answer, likely follow-up |
| Traps | What people get wrong |
| Lead angle | How a QA or performance lead would take it further |

Coding notes add: how to recognise the technique, the template, complexity, and solved problems.
HLD and LLD notes add: the draw.io file, its picture, the drawing order with what to say, and code.

## 4. The steps

Each step ends with something that works, is checked, and is saved to Git.

### Part A: the machine

**Step 1. Foundation.** Create the repository, ignore private and machine-only files, count the job descriptions, write
this plan.
*Check:* no company name appears in any tracked file.

**Step 2. Pages and PDFs.** Write `tools/build.py`: walk the folders, turn Markdown into pages with a menu, search and
revise mode (answers hidden until tapped), then print one PDF per topic and one per section. Write `tools/lint.py`: fail
if a topic is missing a part, a question has no answer, or a link is dead. Prove it on three different topics first.
*Check:* tests pass, and PDF pages are looked at as pictures.

**Step 3. Publish.** Create the public GitHub repository, turn on Pages, build on every push.
*Check:* the live address opens, including folders with `+` in the name.

**Step 4. Add notes from anywhere.** An "Add note" page that creates a folder and note, or edits one, through GitHub.
A token is pasted once per device. New notes show at once, before the site rebuilds. Without a token, the page opens
GitHub's own editor.
*Check:* create, read back, edit, name clashes and odd characters are tested.

**Step 5. draw.io pictures.** Write `tools/new_diagram.py` (describe a diagram in a few lines, get an editable `.drawio`
file) and `tools/export_diagrams.py` (make its picture). Include blank templates to practise on.
*Check:* every file opens in draw.io and exports.

### Part B: the notes, most-wanted first

| Step | Folder | Topics |
|---|---|---|
| 6 | QA-Lead | what the industry wants, test strategy, test design, framework design, automation pyramid and shift-left, defects and root cause, metrics and release gates, flaky tests, test data and environments, security testing, BDD and Robot Framework, agile and estimation, leadership and people, behavioural stories, scenario questions, accessibility |
| 7 | Perf-Testing | fundamentals, workload modelling, metrics and percentiles, JMeter, k6, Locust and other tools, monitoring, finding bottlenecks, performance in CI and SLOs, resilience and chaos, capacity planning, reporting and leading, scenario questions |
| 8 | AI | LLM basics, prompts and context, RAG, agents, MCP and tool calling, evaluating LLMs, testing RAG and agents, AI security, using AI in QA, performance of AI systems, machine learning basics, AI system design |
| 9 | API-Testing | HTTP and REST, pytest API framework, authentication, schema and contract tests, GraphQL and gRPC, mocking and async, scenario questions, Kafka and events |
| 10 | CI-CD-Cloud | Git, pipelines, Jenkins and GitHub Actions, Docker, Kubernetes, AWS, infrastructure as code, Go for testers |
| 11 | C-Coding, C++-Coding, Python-Coding | the same techniques in all three (below) |
| 12 | Python-Language | core, functions and decorators, OOP, iterators and generators, memory, concurrency, errors and files, pytest, tricky output |
| 13 | Selenium | architecture, locators, waits, page objects, framework with pytest, Grid, hard interactions, core Java, Java with TestNG, mobile with Appium |
| 14 | Playwright | architecture, locators and auto-wait, pytest fixtures, network and API, parallel and tracing, comparison with Selenium and Cypress, TypeScript, core JavaScript |
| 15 | SQL-Databases | queries and joins, window functions, indexes and plans, transactions, NoSQL, testing data pipelines |
| 16 | Benchmarking | method and statistics, microbenchmarks, CPU profiling, memory, disk and network, regression detection |
| 17 | Linux-Commands | files and text, processes, networking, performance triage, scripting, logs and services, scenarios |
| 18 | Networking | layers, TCP, UDP and QUIC, DNS and DHCP, HTTP versions, TLS, routing and NAT, load balancers, Wireshark, scenarios |
| 19 | OS | processes and threads, scheduling, synchronisation, deadlock, memory, virtual memory, file systems and I/O, system calls, scenarios |
| 20 | Computer-Architecture | pipeline, caches, coherence, memory ordering, branch prediction, NUMA and I/O, x86 and ARM, counters |
| 21 | HLD | how to run the round, building blocks, estimation, URL shortener, rate limiter, notifications, chat, news feed, key-value store, metrics monitoring, load-testing platform, test automation platform, job scheduler, payments, RAG assistant, more designs in short |
| 22 | LLD-C++ | how to run the round, SOLID, UML, patterns, LRU cache, parking lot, rate limiter, logger, thread pool, elevator, Splitwise, ticket booking, test framework, state machines and games |
| 23 | C++-Language | basics, memory and RAII, smart pointers, move semantics, virtual functions, templates, STL, concurrency, modern features, undefined behaviour |
| 24 | C-Language | pointers, memory, strings, structs and alignment, storage classes, bit tricks, preprocessor and build, function pointers, tricky output |

**The coding techniques** (same folder names in all three languages): hashmap, two-pointers, sliding-window,
prefix-sum, stack, queue-deque, priority-queue, binary-search, linked-list, trees, trie, graph-traversal,
graph-paths, backtracking, dp-basics, dp-subsequence, greedy-intervals, sorting, bit-manipulation, matrix-math,
strings, design-structures, sdet-coding (log parsing, percentiles, retry, rate limiting).

How each content step is done:

1. Search the web for the questions most commonly asked on the folder's topics, and list them.
2. Write the notes, most-wanted topic first, covering every question on that list plus the ones the job descriptions imply.
3. Put code in source files, then compile and run its tests.
4. Run the checker, build the pages and PDFs, look at a sample.
5. Commit, push, tick the topics in PROGRESS.md.

### Part C: finish

**Step 25. Priority board.** A front page that shows topics by demand in job descriptions, with links straight to the
notes, so study time goes where it counts.

**Step 26. Final check.** Fresh build from nothing, all code tests, every link, PDFs looked at, live site opened on a
phone-sized screen, privacy search repeated, and an honest list of what is still open.

## 5. What could go wrong, and the test that guards it

| Risk | Expected behaviour | Guarded in |
|---|---|---|
| Folder names with `+`, spaces or `#` | Links and PDFs still open | Step 2 |
| Closed answers print as closed | PDFs show every answer | Step 2 |
| Long code lines cut off in a PDF | Lines wrap | Step 2 |
| Two devices edit the same note | The second save is refused with a clear message, text is kept | Step 4 |
| A note containing HTML or script | Shown as text, never run | Steps 2 and 4 |
