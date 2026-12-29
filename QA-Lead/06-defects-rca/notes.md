---
title: Defects, triage and root cause analysis
priority: 1
jd: Defect management / RCA
---
## Keywords to say
severity versus priority · reproducible steps · defect lifecycle · triage · root cause · five whys · fishbone · blameless postmortem · escaped defect · corrective and preventive action · bisect

## 30-second answer
A good defect report lets a developer reproduce the problem **without talking to me**: steps, expected, actual, environment, evidence, impact. Severity is how badly it breaks, priority is how soon to fix it. For serious defects I go past the fix and ask three questions: why did it happen, why did we not catch it, and what changes so that this **class** of defect cannot return.

## Learn
### A defect report that gets fixed
```text
Title:     Checkout returns 500 when a coupon and gift card are used together
Build/env: 4.12.0, staging, Chrome, account type: member
Steps:     1. Add any item  2. Apply coupon SAVE10  3. Pay part with a gift card  4. Place order
Expected:  Order is placed, both discounts shown
Actual:    HTTP 500. Order is not created, but the gift card balance IS reduced
Rate:      5 of 5. Not seen with only one discount
Evidence:  request ID, server log lines, screen recording
Impact:    Customer loses money. Workaround: use one discount
```
The strongest line is "Actual": it says what happened to the **data**, not only the screen.

### Severity and priority
| | High priority | Low priority |
|---|---|---|
| **High severity** | Payment fails for everyone | Crash in a feature used once a year |
| **Low severity** | Company name misspelt on the home page | Slight misalignment on a settings page |

Severity is technical and proposed by QA. Priority is a business decision, usually made by product in triage.

### Lifecycle
New → triaged → assigned → in progress → fixed → ready to test → verified → closed. Side paths: duplicate, cannot reproduce, not a defect, deferred, **reopened**. The two worth measuring are reopened (weak fixes or weak reports) and age by severity.

### Finding the root cause
1. **Stabilise first** if users are affected: roll back, switch off the flag.
2. **Build a timeline** from logs, deployments, configuration and traffic.
3. **Narrow it down:** what changed, who is affected, and who is **not** affected?
4. **Form one theory and try to disprove it.** Change one thing at a time.
5. **Confirm:** can you switch the fault on and off?
6. **Five whys** until you reach something the team can change.

| Why? | Answer |
|---|---|
| Why did orders fail? | The database connection pool was empty |
| Why was it empty? | Connections were not returned after an error |
| Why were they not returned? | The error path skipped the close call |
| Why was that not caught? | No test covers a failing query |
| Why not? | Our review checklist and fault tests do not cover error paths |

The fix is one line. The **prevention** is a fault-injection test and a static rule for unclosed resources.

### Postmortem in one page
Impact, timeline, root cause, what went well, what went badly, actions with an owner and date. **Blameless** means we ask how the system let a reasonable person make that mistake.

## Interview questions
### What makes a good bug report?
Clear title with the condition, minimal steps, expected and actual, environment and build, how often it happens, evidence, and impact. I test my own report by following the steps from a clean state. I also state what I **ruled out**, which often saves the developer an hour.

### Explain severity and priority with examples.
Severity is the damage, priority is the order of work. High severity and low priority: a crash on a screen nobody uses this month. Low severity and high priority: the wrong logo on launch day. If product and QA disagree on priority, I bring data on affected users and let product decide.

### Describe the defect lifecycle.
Walk the states above in one breath, then add the lead's part: "I run triage twice a week, keep it to 30 minutes, and watch three things: high severity items older than the target, reopened defects, and defects with no owner."

### A developer says "it is not a bug" or "works on my machine". What do you do?
I assume we are both right about what we saw. I compare build, data, configuration and browser, and offer to reproduce it together. If it behaves as specified but looks wrong, it is a requirement question, so I bring product in with the user's impact. I argue with evidence and never through the ticket comments.

### You cannot reproduce a defect. What next?
Collect more: exact time, user, request ID, logs, device, network. Look for conditions: concurrency, data size, time zone, cache state, first use. Vary one at a time, and run it in a loop. If it still hides, add logging at the suspected point, keep it open with a review date, and state the risk. "Cannot reproduce" is a status, not a conclusion.

### A critical defect reached production and your team missed it. What do you do?
First restore service with the on-call team. Then tell stakeholders plainly what happened and what we are doing. Then the analysis: which level should have caught it, and why it did not. Finish with one or two actions that remove the class of defect, and check in a month that they worked. I own the gap as the lead and do not name an individual.

### A fixed defect keeps coming back. Why?
Usually one of: the symptom was patched and not the cause, the fix was lost in a merge, there is no regression test, or two code paths have the same fault. I would add an automated test that fails without the fix, search for the same pattern elsewhere, and check the branch process.

### Tell me about the hardest bug you found.
Prepare one story with: symptom, why it was hard, how you narrowed it, the cause, and the prevention. Good choices are intermittent: a race, a leak that needs hours, a failure only under load. Spend most of the time on the **narrowing**, because that is the skill being tested.

### How do you find which commit caused a regression?
`git bisect` with an automated check: it halves the range each time, so 1,000 commits need about 10 steps. For a performance regression, the check compares a median from several runs against a threshold, because one run is too noisy.

### How do you run a triage meeting?
Fixed time, product and engineering present, tickets readable before we start. For each: is it real, how bad, who owns it, which release. No debugging in the meeting. We leave with an owner and a target for every high severity item.

### There are 300 open defects and two weeks to release. What do you do?
Sort by severity and affected users. Close duplicates and stale items after a quick check. Agree with product on the list that must be fixed, usually under 30. Document the rest as known issues with workarounds. Then ask why 300 built up, and set a limit for the next release.

### How do you report defects found by automation?
A failed check is not yet a defect. A person confirms it, removes environment and test errors, then files it with the request ID, logs and a link to the run. Automatic ticket creation without triage fills the tracker with noise.

## Traps
- Stopping root cause analysis at "human error" or "missed test case".
- Mixing up severity and priority under pressure. Use the logo example.
- Reporting only what the screen showed, not what happened to the data.
- Actions such as "be more careful". An action must change a system.

## Lead angle
Classify escaped defects each quarter by the level that should have caught them: unit, contract, API, performance, monitoring. The biggest group decides the next quarter's investment. That turns defect data into strategy, which is what a lead is paid for.
