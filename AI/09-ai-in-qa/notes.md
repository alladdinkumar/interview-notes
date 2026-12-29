---
title: Using AI in QA work
priority: 1
jd: AI coding assistants, Test case design
---
## Keywords to say
assistant, not autopilot · human review · context · hallucinated API · test oracle · mutation testing · triage · self-healing risk · data privacy · measurable gain · tautological test

## 30-second answer
I use AI where a **draft is quick to check**: test ideas from requirements, test code in our framework's style, log triage, test data, query and script writing. I do not let it decide **what is correct** or whether we release. It reads our code, not our customers' minds, so a test written from the code confirms the code, bugs included. I review everything, prove new tests by making them fail once, keep private data out, and measure the gain.

## Learn
### Where it helps, and what I check
| Use | Gain | Typical failure | My check |
|---|---|---|---|
| Test ideas from a story | High | Generic, invented rules | Compare with the risk list |
| Writing test code | High | Sleeps, weak assertions, invented methods | Review, run, break the code |
| Failure triage | High | Confident wrong cause | Evidence line for each claim |
| Test data | High | Unreal distribution | Rules in code |
| Explaining old code | High | Misses side effects | Read the critical part myself |
| Self-healing locators | Medium | Hides a real defect | Propose a change, never fix silently |
| Release decision | None | No accountability | People decide |

### A good request for test code
```text
Write pytest tests for the function apply_discount (attached), using the style of
test_cart.py (attached): fixtures from conftest.py, no sleep, one behaviour per test.

Business rules, which are the truth, not the code:
- 10% from 1,000, 15% from 5,000, never below zero
- a used code gives error CODE_USED

Cover the boundaries on both sides, wrong types, and a used code.
If a rule is unclear, ask. Do not guess, and do not change the function.
```

### Does the generated test test anything?
A test that passes proves nothing until it has failed for the right reason. **Mutation testing** automates this: change the code in small ways and count how many changes the tests notice.

{{code: mutation.py#mutate}}

## Interview questions
### How do you use AI in your daily testing work?
Give two real examples with numbers. For instance: "It groups nightly failures by cause and drafts the ticket. I check the evidence line. Triage went from about an hour to 15 minutes." Then one place where you decided **not** to use it, and why.

### Which AI coding assistants have you used, and how?
Name them, and describe the way of working: give context files and rules, ask for a plan first, small steps, tests as the check, review of each difference. The method transfers between tools.

### Can AI replace testers?
It replaces typing, not judgement. It cannot know which risk matters to the business, and it is not accountable. The work moves from writing scripts to deciding what to check, checking AI output, and testing AI features. Testers who only execute steps are at risk.

### How do you review AI-generated tests?
Would it fail if the feature were broken? Is the expected value from the requirement, not from the code? Any sleep, any broad exception, any assertion on nothing? Do the called methods exist? Is it a duplicate? Then I break the code once and watch the test fail.

### What is the danger when AI writes both the code and the tests?
Both share the same misunderstanding, so everything is green and wrong. The expected results must come from an independent source: requirement, example from the customer, older system, or a person.

### How do you generate test cases from requirements with AI?
Give the requirement, business rules, risks and our format. Ask for techniques by name and a reason for each case. Then remove inventions and duplicates, add the cases from experience, and link to the requirement. I compare with what we would have written by hand, to learn what it misses.

### What do you think of self-healing tests?
Useful as a **suggestion**: "the button's ID changed, here is the new locator". Dangerous when automatic, because it may click another button and pass. I log each healing, let a person approve it, and prefer stable test IDs, which remove most of the need.

### How do you use AI for defect triage?
Input: failure message, log part, recent changes, history of the test. Output: category, probable cause, **quoted evidence**, confidence. Low confidence goes to a person. I measure how often it was right against the final cause.

### How do you protect company data?
Only approved tools with a suitable contract, no customer data or keys in prompts, masking before use, and clear rules for the team on what may be shared. With an unclear case, I ask the security team before, not after.

### How do you measure whether AI helps?
Before and after: time from story to reviewed test, triage time, escaped defects, share of generated tests that survive review, and maintenance effort. The number of generated tests is not a measure, because more tests may simply mean more work.

### How would you introduce AI tools to a QA team?
One painful task, two volunteers, four weeks, a number to beat. Write down prompts and rules that worked, share them in the repository, train everyone, extend. I also say what stays with people, because fear blocks adoption more than technology does.

### What do you do when AI output looks right but you are not sure?
Ask for the source or evidence, check it against documentation, run it in a safe place, try an edge case. If I cannot verify it, I do not use it.

### How do you keep up with such a fast field?
One trusted newsletter, release notes of the tools we use, and one small experiment each month on our own problem. I judge by our dataset, not by demonstrations.

## Traps
- "AI writes all our tests now." The next question is who checks them.
- Pasting production logs with customer data into a public chat.
- Taking expected values from the present behaviour of the code.
- Counting generated tests as productivity.

## Lead angle
Write a one-page team rule: allowed tools, forbidden data, required review, how to mark generated work, and who is responsible. The answer to the last is always the person who merged it.
