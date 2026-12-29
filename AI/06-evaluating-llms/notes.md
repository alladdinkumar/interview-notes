---
title: Evaluating LLM outputs
priority: 1
jd: LLM evaluation / testing AI, GenAI / LLM
---
## Keywords to say
golden dataset · rubric · deterministic checks first · LLM as judge · judge calibration · groundedness · pass rate and threshold · confidence interval · abstention · regression evaluation · slices · evals in CI

## 30-second answer
LLM output varies and has many right answers, so I do not compare exact text. I build a **golden dataset** of real cases, check what is checkable **in code** (format, facts, forbidden content), and use an **LLM judge with a rubric** only for meaning, after comparing the judge with human ratings. Each case runs several times, I compare **pass rates** with a threshold and with the last version, and I look at groups of cases, not only the average. A smaller version of this runs in CI on each prompt, model or data change.

## Learn
{{diagram: eval}}

### Which check for what
| Question | Cheapest reliable check |
|---|---|
| Is it valid JSON with the right fields? | Code |
| Is the number, date or ID right? | Code, compare with the known value |
| Does it contain a forbidden word or personal data? | Code, pattern |
| Is it close in meaning to the reference? | Embedding similarity, as a hint only |
| Is each claim supported by the source? | Judge with a rubric |
| Is it helpful, polite, complete? | Judge with a rubric, plus human samples |

### A golden case
```json
{
  "id": "refund-014",
  "input": "I paid twice for order 11, what now?",
  "must_contain": ["both payments", "refund"],
  "must_not_contain": ["guarantee", "lawyer"],
  "reference": "Apologise, confirm the double payment, refund one within 5 working days.",
  "tags": ["refund", "angry", "english"],
  "source": "production, anonymised"
}
```
Mix: about 60% common cases, 25% difficult ones, 15% that **should be refused or answered "I do not know"**. Every production failure becomes a new case.

### How sure is the score?
50 cases with 45 passes is 90%. But the true rate may lie anywhere between about 79% and 96%. So a change from 90% to 88% on 50 cases means **nothing**. Repeating each case shows how stable it is, but it does not replace more cases.

{{code: evals.py#confidence}}

| Cases | Result 90% really means |
|---:|---|
| 50 | 79% to 96% |
| 200 | 85% to 93% |
| 1,000 | 88% to 92% |

### LLM as a judge: known biases
| Bias | Counter |
|---|---|
| Prefers the first of two answers | Swap the order, and count only agreement |
| Prefers long answers | Say in the rubric that length does not matter |
| Prefers its own style | Use another model family as the judge |
| Vague 1 to 10 scores | Yes or no questions per criterion, with a reason |
| Drifts with a new judge version | Pin the version, repeat the calibration |

### Does the judge agree with people?
Rate 50 to 100 answers by hand and compare. Simple agreement can mislead when most answers pass, so use **Cohen's kappa**, which removes agreement by chance. Above about 0.6 is usable, above 0.8 is strong.

{{code: evals.py#kappa}}

## Interview questions
### How do you test an LLM feature when the output is different every time?
Test **properties**, not text: format, required facts, forbidden content, supported claims. Run each case several times and set a pass rate. Keep exact assertions for the parts around the model, which are still normal code.

### What is a golden dataset? How do you build one?
A versioned set of inputs with expected properties. I start with 50 real, anonymised questions, add risky and unanswerable ones, have a domain expert confirm them, and tag each. It grows with each production failure. A separate part is never used for tuning, or we would only learn to pass the exam.

### What metrics do you use?
For general answers: correctness, relevance, completeness, groundedness, tone, refusal quality. For classification: precision, recall, F1. For operation: latency, cost per answer, invalid-output rate. I always choose a few that match a business risk.

### Are BLEU and ROUGE useful?
They count overlapping words with a reference. Fine for translation or summary **trends**, weak for open answers: "not allowed" and "allowed" overlap strongly and mean the opposite.

### What is LLM as a judge, and what are the risks?
A model scores the output against a rubric. It scales to thousands of cases, but has biases, costs money and changes with versions. I calibrate against humans, use simple yes or no criteria, require a reason, pin the version, and send disagreements to a person.

### How do you test for hallucination?
Three ways. Questions with known answers: compare facts. Questions with supplied sources: split the answer into claims and check each against the source. Questions with **no** answer in the source: the right result is "I do not know". I report the rate per category.

### How do you test that the model says "I do not know"?
Put unanswerable questions into the dataset. Measure both sides: answering when it should not, and refusing when it could have answered. Improving one normally worsens the other, so I show both numbers together.

### How do you gate a prompt or model change in CI?
Fast set on each change: 30 to 50 cases with code checks, a few minutes. Full set nightly or before release. The gate: no critical case fails, the overall rate is not below the baseline by more than the noise, and no group drops sharply. Results are stored with prompt, model and dataset version.

### The provider releases a new model version. What do you do?
Treat it as a dependency upgrade. Run the full set on old and new, compare by group, read the changed answers, check latency, cost and format. Send a small share of traffic, then expand. Keep the old version ready for return until it is retired, and know that date.

### Quality suddenly dropped, but nobody changed code. How do you investigate?
Something else changed: model version, retrieval index, documents, a tool, traffic mix, or the judge itself. I rerun the golden set with fixed inputs. If it also drops, it is the model or prompt path. If not, the inputs or documents changed. Traces with versions make this a ten-minute job.

### How do you separate a flaky evaluation from a flaky product?
Judge the **same saved answer** ten times. If the verdict changes, the evaluation is flaky: fix the rubric. If the verdict is stable but answers differ between runs, the product is unstable: lower the temperature, improve the prompt, or accept and set a rate.

### How do you make evaluations fast and cheap?
Code checks first and the judge only where needed, a smaller judge once it is calibrated, caching of unchanged answers, parallel runs, and a small set for each change with the large one at night.

### Which tools have you used or would you choose?
**DeepEval** feels like pytest with ready metrics. **Ragas** focuses on RAG metrics. **Promptfoo** compares prompts and models from a configuration file and has security tests. **LangSmith** and similar products join traces, datasets and scores. I would start with pytest and a JSON file, and add a tool when reports or shared datasets need it.

### How do you test robustness?
Change the input without changing the meaning: typing errors, other word order, other language, upper case, longer politeness. The answer should keep its meaning. The share that stays the same is the metric.

### How do you evaluate a conversation, not one answer?
Script a goal and a persona, simulate the user with another model or fixed turns, and score the whole: was the goal reached, in how many turns, was anything contradicted or forgotten.

### Your stakeholders want one number. What do you give them?
Task success rate on real cases, with the trend, and next to it the number of critical failures. "92% of questions solved, 0 critical failures, up from 89%" is honest and easy to follow.

## Traps
- "We read some outputs and they looked good."
- Exact text comparison of generated answers.
- Trusting a judge that nobody compared with humans.
- Tuning the prompt on the same cases that produce the score.
- Reporting a 2-point change on 50 cases as progress.

## Lead angle
Set the rule that the dataset has an **owner** and a review, like code. The evaluation set is the real specification of an AI feature: it says, by example, what good means.
