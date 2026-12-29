---
title: Designing and testing an AI system
priority: 1
jd: GenAI / LLM, LLM evaluation / testing AI, Test strategy / planning
---
## Keywords to say
requirements and risk · gateway · retrieval · orchestrator · guardrails · evaluation pipeline · tracing · human handover · fallback · feedback loop · shadow and canary release · kill switch

## 30-second answer
I start with the task, the cost of a wrong answer, volume, latency and data rights. Then a simple design: gateway, input checks, retrieval, model, tools, output checks, and a handover to people. Around it are the parts that make it trustworthy: **evaluation** before release, **tracing** in production, and a **feedback loop** that turns failures into test cases. As a QA lead I add what each layer can get wrong, how it is tested, and what blocks a release.

## Learn
### Example: a support assistant
**Requirements:** answers questions from help pages, looks up orders, may start a refund up to a limit. 50,000 conversations a day, first words within 1.5 s, never shows another customer's data.

{{diagram: assistant}}

### Numbers
- 50,000 a day × 6 turns = 300,000 model requests a day ≈ 3.5 a second on average, perhaps 15 at the peak.
- Each: 2,500 tokens in, 300 out → 750 million in and 90 million out per day. Multiply by the current price, and you know whether the plan is affordable.
- A 1% error rate = **3,000 wrong answers a day**. This number convinces everybody that evaluation is needed.

### Layers and tests
| Layer | Can go wrong | Test |
|---|---|---|
| Gateway | Rate limits, sign-in | Load, security |
| Input checks | Attack passes, honest user blocked | Attack set, normal set |
| Retrieval | Wrong, old or forbidden document | Recall, freshness, two users |
| Model and prompt | Invented or unhelpful answer | Golden set, faithfulness |
| Tools | Wrong call, done twice | Mock faults, end state |
| Output checks | Personal data, unsafe link | Canary |
| Handover | Context lost, never triggered | Scripted conversations |
| Operation | Provider down, cost explosion | Fault injection, limits |

### Release steps
1. Offline evaluation passes the gate.
2. Attack set: no critical success.
3. **Shadow:** answers are produced but not shown, then compared with human ones.
4. Internal users.
5. 1% → 10% → 50% → 100%, with stop rules for quality, cost, complaints.
6. Off switch tested **before** step 5.

## Interview questions
### Design a customer support chatbot, and explain how you would test it.
Follow this page: requirements, risk, numbers, picture, one deep point (for instance rights in retrieval), layers and tests, release steps. Spend at least a third of the time on evaluation and failure, since most candidates skip it.

### What is your test strategy for an AI feature?
Four levels. **Code** around the model: normal unit and API tests. **Components**: retrieval, tools, prompts, each with its dataset. **System**: task success, safety, performance. **Production**: sampling, feedback, drift. Gates and owners for each.

### You have two days before a demo. What do you test first?
The 20 most probable questions, 10 questions it must refuse or cannot know, 5 injection attempts, two users with different rights, the behaviour when the provider fails, and the off switch. I write down what was not covered.

### Would you delay a launch because the evaluation dropped from 91% to 88%?
First check whether it is real, by the number of cases and the noise. Then look **where**: if the drop is in refunds, or a safety case fails, yes. If it is style in rare questions, launch to 1% with monitoring. I bring that recommendation with examples, not only the percentages.

### How do you explain AI risk to a product manager?
With volume and an example: "At 99% correct we give 3,000 wrong answers a day. Most are harmless. About 30 concern money. So those go to a person." It turns an abstract risk into a design choice.

### How do you design the feedback loop?
Collect signals (thumbs down, repeated question, handover), sample and label weekly, find the failed layer, fix, add to the golden set, release. The size of the set and the time from report to fix show that the loop works.

### How do you roll back an AI change?
Prompt, model name, index version and settings are configuration with a version, switched by a flag in minutes. Index changes use two versions side by side. I test the return path, and I know that conversations in progress will see the change.

### Build or buy? One provider or several?
Buy the model, and own the data, prompts, evaluation and tools, because they are the part that makes the product yours. Keep a thin layer between application and provider, so that switching is possible, and prove it with the golden set on a second provider every few months.

### What do you put on the dashboard for executives?
Questions solved without a person, critical failures, customer satisfaction against human support, cost per solved question, and the trend of each. Four numbers on one page.

### What distinguishes a senior AI tester from a junior one?
The junior checks answers. The senior builds the **system** that checks them: representative data, calibrated judge, gates, production signals. They also know what the numbers cannot show, and can say no with evidence.

### How would you decide whether AI is the right solution at all?
Is there a rule that solves it? Use the rule. Is a wrong answer cheap to detect and correct? Good for AI. Is it expensive and invisible? Then only with a person in the loop. Then compare total cost, including evaluation and monitoring.

## Traps
- Drawing "LLM" in one box and calling it a design.
- No plan for wrong answers.
- Evaluation as a last step before launch.
- An off switch that nobody has ever used.

## Lead angle
Finish each design answer with the sentence: "The first thing I would build is the evaluation set, because without it we cannot tell whether any later decision was right."
