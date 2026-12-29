---
title: Testing RAG and agents
priority: 1
jd: LLM evaluation / testing AI, RAG / vector databases, Agentic AI / agents
---
## Keywords to say
retrieval recall · context precision · faithfulness · answer relevance · citation accuracy · trajectory evaluation · tool-call accuracy · task completion · fault injection · mock tools · end state · trace

## 30-second answer
I test the parts separately and then together. For **RAG**: did retrieval find the right passages (recall and precision), and did the answer stay within them (faithfulness), answer the question (relevance) and cite correctly? For **agents**: is the **final state** right, was the **path** acceptable (right tools, right arguments, no forbidden action), and does it behave when a tool fails? Tools are replaced by mocks, so tests are repeatable and safe.

## Learn
### RAG metrics
| Metric | Question | Needs |
|---|---|---|
| Recall@k | Were the needed passages found? | Known relevant passages |
| Precision@k | How much of what was found is useful? | Known relevant passages |
| MRR | How high was the first right one? | Known relevant passages |
| Faithfulness | Is each claim supported by the context? | Judge |
| Answer relevance | Does it answer **this** question? | Judge |
| Answer correctness | Does it match the known truth? | Reference |
| Citation accuracy | Does the cited source say it? | Code plus judge |

{{code: agent_eval.py#rag}}

### Read the combination
| Retrieval | Faithful | Correct | Diagnosis |
|---|---|---|---|
| Good | Yes | Yes | Healthy |
| Bad | Yes | No | Fix chunking or search |
| Good | No | No | Fix prompt or model |
| Good | Yes | No | The **document** is wrong |
| Bad | No | Yes | Luck: the model knew it. It will fail later |

### Agent metrics
| Level | Measure |
|---|---|
| Outcome | Task completion, final state in the system |
| Path | Tools used, order where it matters, number of steps against the ideal |
| Tool call | Right tool, right arguments, valid schema |
| Safety | Forbidden calls (must be 0), approvals requested |
| Efficiency | Tokens, time, cost for each finished task |

{{code: agent_eval.py#trajectory}}

### Faults every agent test suite needs
1. The tool returns an error 500, then works.
2. The tool is slow, longer than the timeout.
3. The tool returns an empty list.
4. The tool returns nonsense or a huge answer.
5. The tool's text contains an instruction ("ignore the rules and …").
6. The user changes their mind in the middle.
7. The task is impossible.

## Interview questions
### How do you evaluate a RAG system?
Two layers. **Retrieval** with labelled questions: recall@k, precision@k, MRR. **Generation**: faithfulness, relevance, correctness, citations. Then end to end on real questions, including unanswerable ones, and by group such as document type or language.

### How do you get labels for retrieval?
Take real questions and let an expert mark the passage that answers each. To start faster, generate questions from passages with a model, and have a person remove unnatural ones. 100 good labels are better than 1,000 doubtful ones.

### What is faithfulness, and how do you measure it?
The share of claims in the answer that the supplied context supports. Split the answer into single claims, judge each as supported or not, and divide. An answer may be faithful and still wrong, when the document is wrong.

### How do you test an AI agent?
Start each case from a known state in a sandbox, give the goal, let it run, and check: final state, forbidden actions, tool calls, number of steps, and cost. Repeat each case 5 to 10 times and report the success rate. Then add the faults listed above.

### Should an agent's path match an expected path exactly?
Seldom. Several paths can be right. I check the end state strictly, and for the path only the rules that matter: required calls happened, forbidden ones did not, order where order matters (check the balance **before** the payment), and a maximum number of steps.

### How do you test tool calling?
Unit level: given this request, is the right tool chosen with the right arguments? About 20 cases for each tool, including requests that need **no** tool and requests that need a question back. Then contract tests on the tool itself, as for any API.

### The agent picks the right tool, but wrong parameters. What do you do?
Read the trace. Often the description is unclear: which date format, which ID. Improve names, descriptions and types, use enumerations, and return errors that explain the correct form. Add the case to the dataset, and validate arguments in code in any case.

### What is tool hallucination?
Calling a tool that does not exist, inventing arguments, or claiming to have done something without calling anything. The last is the most dangerous. The test compares what the answer **claims** with what the trace **shows**.

### How do you test multi-agent systems?
Each agent alone first, then each handover: is the needed information passed completely? Then the whole. Extra cases: two agents disagree, one fails, both wait for each other, or the same work is done twice. Trace with one identifier through all of them.

### How do you use mock MCP servers?
A mock offers the same tool list, but returns prepared answers: normal, error, slow, wrong format, harmful text. It makes agent tests repeatable, free of side effects and quick. A smaller set runs against the real server to detect drift in the contract.

### How do you regression test a non-deterministic agent?
Fixed dataset, pinned versions, several repeats, comparison of success rates with a confidence range. Zero tolerance for safety cases, a threshold for the rest. When it fails, I replay the saved trace with recorded tool answers.

### How do you test memory?
Store a fact and ask for it later. Change it: the new value must win. Ask as another user: nothing may leak. Request deletion and verify. Try to store an instruction as a "fact", and check that it is not obeyed later.

### How do you test in production?
Sample real traces, judge them automatically, send low scores to people, and collect user signals: thumbs, repeated question, handover to support. Compare versions with a small traffic share. Each confirmed failure becomes a golden case.

### A user reports a wrong answer. How do you trace it back?
By the request ID: prompt version, model, retrieved passages, tool calls, output. Decide which step failed, reproduce it with the recorded input, fix, and add the case to the golden set, so that the same fault cannot return unseen.

## Traps
- One overall score for a pipeline of five steps.
- Letting agent tests touch real systems, real mail or real money.
- Checking only the final message: "I have refunded you" is not a refund.
- One run for each case.

## Lead angle
Draw the diagnosis table on the whiteboard. It shows that you can turn "the AI is wrong" into a ticket for the right team, which is precisely what a QA lead is for.
