# Progress

What is finished in [PLAN.md](PLAN.md). The topic table is filled in by `tools/progress.py` from the notes that exist and
pass the checker, so it cannot say something is done when it is not.

## Steps

- [x] **1. Foundation**: repository, private files ignored, 91 job descriptions counted, plan written
- [x] **2. Pages and PDFs**: Markdown to web pages and PDFs, checker, tests, proved on a coding topic in three languages
- [x] **3. Publish**: live at <https://alladdinkumar.github.io/interview-notes/>, rebuilt on every push
- [x] **4. Add notes from anywhere**: a trial note sent with the same GitHub request as the page got its web page and PDF on the live site, and was removed again. The page itself still has to be used once with your own token on each device
- [x] **5. draw.io pictures**: a few lines of text become an editable `.drawio` file and its picture
- [x] **6. QA-Lead**: 16 topics, accessibility was added in step 25
- [x] **7. Perf-Testing**: 13 topics, with a practice server and working JMeter, k6 and Locust scripts
- [x] **8. AI**: 12 topics, each with an offline example that runs without any paid model
- [x] **9. API-Testing**: 8 topics, with a small shop API and a pytest suite that really runs
- [x] **10. CI-CD-Cloud**: 8 topics. Docker, Kubernetes, Terraform and Jenkins examples were read and their YAML parsed, but not run
- [x] **11. Python-Coding, C++-Coding, C-Coding**
- [x] **12. Python-Language**: 9 topics, including a quiz whose outputs are checked by a script
- [x] **13. Selenium**: 10 topics (core Java was added) with a practice shop. Python and Java examples run in Chrome, the suite also through a real Grid. The Docker file and the Appium example were not run
- [x] **14. Playwright**: 8 topics (core JavaScript was added), all examples run in Python and TypeScript
- [x] **15. SQL and databases**: 6 topics, every query result in the notes is checked in SQLite
- [x] **16. Benchmarking**: 6 topics, examples in Python and C++ run on Windows and Linux; fio, iperf3 and perf commands are shown but were not run
- [x] **17. Linux-Commands**: 7 topics; the shell examples are run with their expected output, those that need Linux on GitHub's machine
- [x] **18. Networking**: 10 topics, protocols shown with small programs that run
- [x] **19. OS**: 9 topics, including Windows kernel terms; two C examples run on Linux only
- [x] **20. Computer-Architecture**: 8 topics with small simulations of a pipeline, a cache, MESI and branch prediction
- [x] **21. HLD**: 16 topics, each design with a draw.io file, the order of drawing with what to say, and code for its core
- [x] **22. LLD-C++**: 14 topics, each class design with a diagram and a complete C++ program that checks itself
- [x] **23. C++-Language**: 10 topics with programs that check themselves, two pictures (vtable, control block)
- [x] **24. C-Language**: 9 topics with programs that check themselves, two pictures (memory layout, padding)
- [x] **25. Priority board**: front page table by demand, main notes first, and three topics added that job descriptions ask for
- [x] **26. Final check**: build from a fresh copy, all code on Windows and Linux, links, phone width, PDFs, privacy search

## Topics

<!-- topics:start -->
**248 of 248 topics finished, 2145 questions answered** (coding questions counted once).

| Done | Folder | Topics | Questions |
|:-:|---|---|---|
| x | QA-Lead | 16 of 16 | 183 |
| x | Perf-Testing | 13 of 13 | 158 |
| x | Benchmarking | 6 of 6 | 58 |
| x | AI | 12 of 12 | 153 |
| x | API-Testing | 8 of 8 | 110 |
| x | Selenium | 10 of 10 | 104 |
| x | Playwright | 8 of 8 | 75 |
| x | CI-CD-Cloud | 8 of 8 | 111 |
| x | SQL-Databases | 6 of 6 | 64 |
| x | Python-Coding | 23 of 23 | 135 |
| x | C++-Coding | 23 of 23 | 135 |
| x | C-Coding | 23 of 23 | 135 |
| x | Python-Language | 9 of 9 | 107 |
| x | C++-Language | 10 of 10 | 122 |
| x | C-Language | 9 of 9 | 104 |
| x | HLD | 16 of 16 | 158 |
| x | LLD-C++ | 14 of 14 | 133 |
| x | Linux-Commands | 7 of 7 | 78 |
| x | OS | 9 of 9 | 101 |
| x | Networking | 10 of 10 | 108 |
| x | Computer-Architecture | 8 of 8 | 83 |
<!-- topics:end -->

## Shown in the notes but not run

These need software that this computer does not have. Each note says so beside the example.

- Docker, Kubernetes, Terraform and Jenkins files, and the Docker file for Selenium Grid
- Mobile tests with Appium
- The Kafka example with a real broker (its rules are tested with a small model instead)
- The Redis script and the PostgreSQL statements in the design folders (the other SQL is checked in SQLite)
- The kernel test (KUnit), the axe accessibility test, fio, iperf3 and perf commands

## Log

- **29 Dec 2026**: Counted the job descriptions. API testing (76%), CI/CD (84%), SQL (34%) and AI had no folder, so they were added.
- **29 Dec 2026**: Builder, checker, note page and PDFs working. Code font no longer merges `!=` and `<=` into one symbol.
- **29 Dec 2026**: QA-Lead finished. The link check now decodes a link fully before trusting it, after a security review found a triple-encoded link would pass.
- **29 Dec 2026**: Perf-Testing finished. The JMeter plan, k6 script and Locust file were run against the practice server. All of them found its limit of about 195 orders a second or stayed below it as planned.
- **29 Dec 2026**: PDF code blocks still merged `<=` into one symbol, and long code left pages half empty. Both fixed, with a test that reads the printed PDF.
- **29 Dec 2026**: AI finished. MCP facts were read from the 2026-07-28 specification, security lists from the OWASP 2026 LLM list and the agentic list.
- **29 Dec 2026**: API-Testing and CI-CD-Cloud finished. This computer has no Docker, Kubernetes or Terraform, so those examples are not run. The Python examples are.
- **29 Dec 2026**: The 23 coding techniques are finished in Python, C++ and C. Every solution has a small test and runs here and on GitHub. Python versions are also compared with slow, simple versions on random input.
- **29 Dec 2026**: Python-Language finished. Version facts were read from python.org, including that the new garbage collector of 3.14 was taken back.
- **29 Dec 2026**: Selenium finished. Two real problems turned up while testing the examples and are now in the notes: Chrome's leaked-password warning swallows a click, and a BiDi session closes dialogs by itself.
- **29 Dec 2026**: Playwright finished. Release facts up to version 1.66 were read from playwright.dev. TypeScript files are now really checked, and those marked for Node.js are run.
- **29 Dec 2026**: SQL-Databases finished. `run_sql.py` compares each query with the result written below it.
- **29 Dec 2026**: Benchmarking finished.
- **29 Dec 2026**: Linux-Commands finished. Shell examples now carry their expected output, and the checker compares it.
- **29 Dec 2026**: Networking finished, with two new diagrams (life of a TCP connection, from the address bar to the page).
- **29 Dec 2026**: OS finished. GitHub's Linux run found a timing error in one shell example (it looked at a process before it had started). Repaired.
- **29 Dec 2026**: Computer-Architecture finished.
- **29 Dec 2026**: HLD finished. One topic more than planned: shorter answers for ten further designs.
- **29 Dec 2026**: LLD-C++ finished. One topic more than planned: vending machine, ATM and tic-tac-toe.
- **29 Dec 2026**: C++-Language finished, with a hand-built vtable and a hand-built `shared_ptr` as practice.
- **29 Dec 2026**: C-Language finished: all planned topics are written. Compared OS, networking, architecture and C with common question lists from the web and added what was missing: segmentation, demand paging, banker's algorithm, convoy effect, TLB shootdown, rules of coherence.
- **29 Dec 2026**: Priority board corrected: it often named side notes first, and a note showed the highest percentage of any of its tags. Now the main topic counts. The board also showed gaps, so Kafka, Go and accessibility were added.
- **29 Dec 2026**: Final check so far: 268 pages fit a phone, no broken link among 14,683, a fresh copy builds the same site. Found and fixed: aligned table columns did not show on the web pages. The k6 stress profile was run and its result written into the note.
- **29 Dec 2026**: Final check finished: 271 pages fit a phone, 14,888 internal links work, 248 topic PDFs with 905 pages have no cut or empty page. Adding a note was tested on the live site.
- **29 Dec 2026**: A second reading found mistakes in the text that no build can see, now corrected: a crossed k6 threshold does not stop the run (measured), `1 << 31` is allowed since C++20, the vtable picture did not match its code. Two obvious C questions were added, and the C++23 example is now run.
- **29 Dec 2026**: Notes can now contain pictures (png, jpg, gif, webp). Before, one picture link in a note stopped the whole site from updating. A link that leads nowhere is now named on the page instead.
