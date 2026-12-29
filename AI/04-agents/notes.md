---
title: Agentic AI and agents
priority: 1
jd: Agentic AI / agents
---
## Keywords to say
goal, plan, act, observe · ReAct loop · tool use · short-term and long-term memory · orchestration · multi-agent · stopping condition · human in the loop · trajectory · idempotent actions · guardrails

## 30-second answer
An **agent** is a model in a loop with tools: it gets a goal, decides the next step, calls a tool, reads the result and repeats until done. A chatbot answers, an agent **acts**. This flexibility brings new risks: wrong tools, endless loops, rising cost and irreversible actions. So a good agent has few well-described tools, step and cost limits, approval for dangerous actions, and full traces. If the steps are known in advance, I prefer a plain workflow.

## Learn
{{diagram: agent}}

### Parts of an agent
| Part | Purpose | What can fail |
|---|---|---|
| Model | Decides the next step | Wrong plan, invented tool |
| Instructions | Goal, rules, limits | Ignored after many steps |
| Tools | Act and look up | Wrong tool, wrong arguments |
| Memory | Remember within and between tasks | Old or poisoned facts |
| Loop or orchestrator | Runs steps, applies limits | Never stops |
| Guardrails | Permissions, approval, filters | Checked only in the prompt |

### The loop in code
{{code: agent.py#loop}}

### Patterns
| Pattern | Idea | Use when |
|---|---|---|
| ReAct | Think, act, observe, repeat | Next step depends on the last result |
| Plan and execute | Full plan first, then steps, replan on surprise | Longer tasks |
| Reflection | Review its own result against criteria | Code, writing |
| Router | Choose one of several paths | Clear categories |
| Orchestrator and workers | One plans, several work in parallel | Independent parts |

### Memory
**Short-term** is the current context. **Long-term** is stored outside and retrieved: facts about the user (semantic), past events (episodic), and how to do things (procedural). Write rules matter more than storage: what may be saved, for how long, who can delete it.

### Workflow or agent
Fixed steps → write code and call the model inside a step. It is cheaper, faster and testable. Open steps that depend on findings → agent. Many successful products are workflows with one small agent part.

## Interview questions
### What is agentic AI? How is it different from a normal LLM call?
One call returns text. An agent pursues a goal through several steps, chooses tools, reacts to results, and changes systems. So testing moves from "is the text good" to "was the **path** right, and is the final state correct?"

### Explain the ReAct pattern.
Reasoning and acting alternate: think what is needed, call a tool, observe the result, think again. It grounds decisions in real results. Weak points are loops, long contexts and errors that build up, so it needs limits.

### Single agent or several?
Start with one. Add more only when tasks are truly independent, need different tools or permissions, or no longer fit in one context. Each handover loses information, and cost multiplies. I ask for proof on the same dataset that several agents score better.

### How do you prevent infinite loops?
Maximum steps, time and cost; detect the same call with the same arguments twice; require progress; and a clear way to stop, such as asking a person. Then I test it with a tool that always fails.

### How do agents recover from errors?
Return errors as readable results, so the model can correct arguments. Retry network errors in code, not in the model. After two failures, change the approach or ask for help. Save progress, so that a restart does not repeat finished actions.

### How do you design tools for an agent?
Few, with clear names and descriptions, narrow purpose, strict argument types, useful error messages, small outputs, and safe repetition. One `refund_order(order_id, reason)` is better than a general `run_sql`. I treat tool descriptions as prompts and test them.

### When must a person approve?
When the action is irreversible, costs money, contacts someone outside, deletes data or touches production. The approval must show **what** will happen exactly, and be enforced in code. Too many approvals lead to blind clicking, so I reserve them for these cases.

### What types of memory do agents have?
Working memory in the context, and long-term: semantic, episodic, procedural. Tests: does it recall the right thing, forget when asked, keep users apart, and ignore instructions hidden in stored text?

### Which frameworks do you know?
LangGraph models the flow as a graph with state and checkpoints, good for control. CrewAI and AutoGen focus on several cooperating agents. Vendors have their own SDKs. For a simple loop plain code is enough, as above. I choose by control, tracing and testability.

### What is A2A?
Agent2Agent, an open protocol for agents from different systems to discover each other and hand over tasks. MCP connects an agent to **tools and data**, A2A connects **agents to agents**.

### How would you use agents in QA?
Log and failure triage, drafting tests from a requirement, exploring an application to find broken pages, updating locators as a proposed change, and collecting evidence for a release report. In each case it proposes, and a person or a gate decides.

### How do you explain an agent's behaviour to non-technical people?
Show the trace as a story: "It was asked to refund. It looked up the order, saw it was over the limit, and asked for approval." A clear audit trail builds more trust than an accuracy percentage.

## Traps
- Using an agent where three `if` statements would do.
- Limits written only in the prompt.
- A tool with administrator rights "for convenience".
- Demonstrating the success case and never the failing tool.

## Lead angle
Ask for the "blast radius" of every agent: the worst thing it can do with its present tools in one minute. If the answer is not acceptable, reduce permissions before improving prompts.
