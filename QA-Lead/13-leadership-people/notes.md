---
title: Leading people and working with stakeholders
priority: 1
jd: Leadership / mentoring
---
## Keywords to say
delegation · coaching · one-to-one · feedback · psychological safety · onboarding plan · hiring bar · influence without authority · expectation setting · bus factor · recommendation with options

## 30-second answer
I lead by making expectations clear, giving people **ownership of outcomes**, and removing obstacles. I run regular one-to-ones, give feedback close to the event, and grow people by handing over slightly larger problems with support. With stakeholders I bring risk and options, never only problems. The test of a lead is whether quality holds when the lead is on holiday.

## Learn
### Building a QA team from nothing: the first 90 days
| When | What | Result |
|---|---|---|
| Days 1–30 | Listen: product, incidents, release process, developers' pain. Smoke test in CI | One page: top risks and gaps |
| Days 31–60 | API coverage of the top five risks, defect triage, performance baseline | Trusted signal on every merge |
| Days 61–90 | Hiring plan, framework others can use, release gate agreed | A strategy people follow |

### Delegation levels
Match the level to the person **and** the task: *do as I say* → *research and suggest* → *decide, then tell me* → *own it*. Tell the person which level it is. Most delegation problems are a mismatch about this.

### Feedback that works
**Situation, behaviour, impact, next step.** "In yesterday's triage (situation) you closed two tickets without a reason (behaviour). The developers now doubt the list (impact). Please add one line when you close one (next)." Praise in the same shape: specific, soon, and in public when they like it.

### Hiring: what to look for
| Signal | How to test it |
|---|---|
| Thinks in risk | "Here is a feature, one day, what do you test?" |
| Can code | Small real task: parse a log, write an API test |
| Debugs | Give a failing test and its logs |
| Communicates | "Explain this defect to a product manager" |
| Learns | "What did you change your mind about this year?" |

### Splitting your time
A useful default: 40% planning, people and stakeholders, 30% review and design, 30% hands-on. In a crisis or with a new team, hands-on goes up. Say that it changes, and why.

## Interview questions
### How would you build a QA team from scratch?
Use the 90-day table. Order of hiring: first a strong engineer who can set up the framework, then someone strong in exploration and domain knowledge, then a performance or platform specialist. Ratio questions, such as one QA for each five developers, depend on risk and on how much developers test.

### What is your leadership style?
"Clear goals, a lot of freedom in how, and regular check-ins. I adapt: a new joiner gets direction and pairing, a senior gets a problem and my support." Follow with one example that shows both.

### How do you handle an underperformer?
Early and in private. First find the cause: unclear expectations, missing skill, personal situation, wrong role. Agree on two or three concrete goals with dates, give support, and meet weekly. Most people recover. If not, involve the manager and HR with written notes. Waiting is unfair to the person and to the team.

### How do you mentor junior engineers?
A goal for each quarter that they choose with me, pairing on the first task of each kind, reviews that explain **why**, and visible ownership of something small within a month. I measure it by what they do without me.

### How do you onboard a new team member?
Day one: accounts, a running environment, and a buddy. Week one: run the suite, fix a small test, read the last three incident reports. Month one: own a feature area. The document is updated by each new joiner, so it stays true.

### How do you deal with conflict between a developer and a tester?
Listen to both separately, then together on the facts: what does the user need, what did we agree? It is usually about an unclear requirement or time pressure, so I fix that. If the conversation is personal, I stop it and continue in private.

### Developers resist writing tests or fixing test failures. What do you do?
Make it easy and useful before making it a rule. Fast tests, clear failures, templates, and pairing. Show one incident that a small test would have caught. Find one supportive developer and let results spread. Then agree the rule with the engineering manager: a red build is the team's first task.

### Automation is "slowing the team down". How do you respond?
Take it seriously and measure. Pipeline time, false failures, time to write a test. It is often true: too many UI tests, or flakes. I fix the top cause within two weeks and show before and after. Then I agree a limit, such as ten minutes for pull requests.

### How do you give bad news to stakeholders?
Early, short, with options. "We found a data loss problem. Fixing it takes three days. Options: move the date, release without this feature, or release to 5% with monitoring. I recommend the second." Never surprise someone in front of others.

### How do you influence without authority?
Bring data, understand what the other person is measured on, propose a small trial, and give them the credit. A two-week experiment is easier to accept than a policy.

### How do you review test code from the team?
Does the test prove something, can it fail, is it independent, is it at the right level, will the failure message help? Style is left to tools. I ask questions more than I give orders, and I praise good tests openly.

### How do you keep the team motivated in repetitive work?
Automate the repetition, rotate what remains, and give everyone a share of time, about 10%, for improvement they choose. Connect the work to users: read support tickets together once a month.

### How do you hire? What do you look for?
Curiosity about failure, coding that fits the level, clear explanation, and honesty about what they do not know. I use the same tasks and scoring for all candidates to be fair, and I look for what the team is missing, not a copy of ourselves.

### What is your vision for QA in an organisation?
"Teams release small changes many times a day without fear. Quality signals are automatic and trusted. QA engineers build that system, explore what machines miss, and advise on risk. Nobody waits for a sign-off."

### Two of your people both want to lead the same project. What do you do?
Ask each what they hope to gain. Split it into real parts, such as design and rollout, or give one the project and the other the next one with a named date. Explain the reason openly. An unclear decision causes more harm than a disappointing one.

### How do you manage a remote team in several time zones?
Written decisions, a few shared hours, handover notes on work in progress, recordings for demos, and one-to-ones at fair times. Results are what I check, not presence.

## Traps
- "I am like a friend to my team." Show that you can have a hard conversation.
- Taking all the credit, or all the work.
- Talking about people management with no example of a difficult case.
- Blaming a previous manager or team.

## Lead angle
Prepare one story in which someone in your team became visibly better: where they started, what you did, what they own today. Interviewers for lead roles remember it more than any framework.
