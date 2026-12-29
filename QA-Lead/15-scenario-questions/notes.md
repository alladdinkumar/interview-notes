---
title: Scenario questions for QA leads
priority: 1
jd: Leadership / mentoring, Quality metrics / release gates
---
## Keywords to say
clarify · impact · options · recommendation · smallest safe step · communicate early · rollback · feature flag · follow-up action · decision owner

## 30-second answer
Scenario questions test **judgement**. Use the same five moves each time: **clarify** the facts, state the **impact**, give two or three **options**, make a **recommendation**, and say how you would **prevent** it next time. Speak calmly and decide. "It depends" is fine only when followed by "on these two things, and here is what I would do in each case".

## Learn
### The five moves, on one example
> *Two hours before release you find that some users cannot log in.*

1. **Clarify:** how many users, since which build, is it already in production, is there a workaround?
2. **Impact:** affects single sign-on users, about 15% of logins, no workaround.
3. **Options:** fix forward, release with the login change switched off, or delay.
4. **Recommend:** switch the change off by flag, rerun the login and smoke suites, release on time.
5. **Prevent:** add single sign-on to the critical journey suite, because it was only tested by hand.

### Who decides
QA gives evidence and a recommendation. The product or release owner accepts business risk. Security and data loss go one level higher. Say this clearly. It shows you know your role.

## Interview questions
### You find a critical bug an hour before release.
Confirm it and measure it: reproducible, how many users, new or already live? Tell the release owner immediately with options, as in the example above. If it is new and affects money, data or security, my recommendation is to hold or switch it off. After release, find out why it was found so late.

### You have two hours to test a build that needs two days.
Ask what changed and what would hurt most. Run the automated smoke and API suites at once, because they cost me nothing. Split the critical journeys and the changed area between people. Report what was covered and what was not, and suggest a limited rollout with monitoring.

### You join in the middle of a release and know nothing about the product.
First day: read the last month's defects, watch a demo, talk to support, run the main journeys myself. Then test where the risk is high and little knowledge is needed: critical paths, recent changes. Ask many questions and write the answers down, because that becomes the onboarding document.

### A key tester is on leave on release day.
This should already be covered: each area has a second person, and the release checklist is written so that anybody can follow it. On the day, I take the most critical part myself or with a developer. Afterwards, I look for other areas where only one person knows how things work.

### Product wants to release and you do not agree.
I make sure they decide with full information: what fails, who is hit, how likely, and what it costs. I propose a safer way to reach the same goal, such as a flag or 5% of users. If they still go ahead, I record the decision, support it fully, and watch the metrics with them.

### A customer is angry about a defect.
Listen, confirm the impact in their words, give a time for the next update and keep it. Provide a workaround if one exists. Internally, treat it as an escaped defect with analysis. I do not promise a fix date that engineering has not agreed to.

### Production is down. What does the QA lead do?
Help to restore, not to blame. Check what changed, run the smoke tests to narrow the broken area, verify the rollback or fix, confirm with synthetic checks, and keep notes for the timeline. The analysis starts after service is back.

### The build has been red for a week and everyone ignores it.
A red build that means nothing is worse than none. Today: split it into a small trusted set that is green, and a set to repair. Then agree a rule: a failure in the trusted set is fixed or reverted within the hour.

### A developer fixed a bug directly in production.
First verify the fix and make sure it is also in the main branch, or it will be lost. Then ask why the normal path was too slow, and create an emergency path: small review, automated smoke, rollback ready, record afterwards.

### Regression takes three days and the business wants weekly releases.
Measure where the three days go. Usually: manual checks that could be API tests, waiting for environments, and serial runs. Plan: automate the top 20 journeys, run in parallel, test by change, and use canaries for the rest. Show progress each release: three days, then one, then hours.

### You are asked to reduce the testing budget by 30%.
Show what each part of the cost protects. Cut low-value work first: duplicate UI tests, unused environments, reports nobody reads. Then present what risk appears at 10, 20 and 30%, so that the decision is made with open eyes.

### Two teams blame each other for an integration failure.
Look at the contract, not the people. Capture the actual message and compare it with what was agreed. If there was no written contract, that is the cause, so we create one and test it in both pipelines.

### Your manager asks you to report better numbers than you have.
I would not. I would show the true number with its trend, the reason and the plan. A report that has been wrong once is never trusted again, and decisions made on it hurt users.

### The new feature works but feels slow.
Turn "feels" into a number: which action, which device, which network, what time? Measure in the browser and on the server, find where the time goes, and compare with a target agreed with product. Then add that number to the tests so it stays fixed.

### An AI tool now writes most of the team's tests. What changes for you?
Review moves from "is the code correct" to "does this test prove something we care about". I require that a generated test is seen to **fail** once, limit the number of tests, keep the risk list human, and watch escaped defects to see whether quality really improved.

## Traps
- Answering at once without asking a single question.
- Choosing the heroic answer, such as working all night.
- Forgetting communication. Half of the marks are for who you tell, and when.
- No prevention step at the end.

## Lead angle
Keep one sentence ready for any release dilemma: "Can we get the benefit for most users today and limit the risk to a few?" Flags, canaries and a tested rollback turn most all-or-nothing arguments into a small, reversible step.
