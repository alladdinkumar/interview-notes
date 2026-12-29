---
title: Prompt and context engineering
priority: 1
jd: Prompt / context engineering
---
## Keywords to say
system prompt · few-shot · structured output · JSON schema · chain of thought · role and constraints · context engineering · prompt versioning · delimiters · output validation · prompt regression

## 30-second answer
**Prompt engineering** is writing clear instructions: role, task, context, constraints, output format and examples. **Context engineering** is wider: deciding **everything** the model sees, meaning instructions, retrieved documents, tool results, history and memory, and keeping it relevant and short. I treat prompts as code: in version control, reviewed, and tested against a dataset before release, because one changed word can move quality in unexpected places.

## Learn
### A prompt that can be tested
```text
You review defect reports for a payments product.

Task: classify the report below.
Rules:
- severity is one of: critical, high, medium, low
- if money or data can be lost, severity is at least high
- if information is missing, set "needs_info" to true and list what is missing
- use only the report. Do not guess.

Examples:
Report: "Refund was issued twice for order 11"  ->  {"severity": "critical", "needs_info": false, "missing": []}
Report: "It does not work"                      ->  {"severity": "low", "needs_info": true, "missing": ["steps", "expected result"]}

<report>
{{report}}
</report>

Answer with JSON only.
```
Why it works: a clear role, fixed choices, a rule for the dangerous case, a way out when unsure, two examples including an unusual one, data separated from instructions, and an output a program can check.

### Techniques
| Technique | Use | Caution |
|---|---|---|
| Zero-shot | Simple, common tasks | Format may vary |
| Few-shot | Fix format and edge cases | Examples bias the answer, so vary them |
| Chain of thought | Multi-step reasoning | Longer and dearer. Reasoning models do it already |
| Structured output | Anything read by code | Valid JSON can still be **wrong** |
| Decomposition | Large task into steps | Errors add up, so check each step |
| Self-check | Ask it to verify against rules | Helps a little, does not replace tests |

### Validate, then repair once
{{code: structured.py#validate}}

### Context engineering: what goes in
1. **Keep** the instructions and the current question.
2. **Retrieve** only relevant documents, best first.
3. **Summarise** old turns, and keep decisions word for word.
4. **Trim** tool output to the needed fields.
5. **Remove** contradictions and old versions, because they confuse the model more than missing data does.

## Interview questions
### What is prompt engineering, and why is it important?
Designing the input so that the output is reliable, checkable and safe. It is the cheapest way to improve quality, and it is part of the product's behaviour. So it needs versions, review and tests.

### System prompt versus user prompt?
The system prompt is set by the application: role, rules, limits. The user prompt is what the person types. The system prompt has priority, but it is **not** a security barrier. Tests should try to override and to extract it, and nothing secret may be in it.

### How do you get reliable JSON?
Use the provider's structured output or tool calling with a schema, give an example, and validate in code. If invalid, send the error back once, and then fail clearly. I measure the invalid rate as a metric. I also check meaning, because schema-valid values can be invented.

### What is chain-of-thought prompting?
Asking for intermediate steps before the answer. It improves multi-step problems. It costs tokens and time, the steps shown are not proof of how the model decided, and for reasoning models it is usually unnecessary.

### How do you test a prompt change?
Like a code change. Run old and new versions on the same dataset with the same model and settings, several times. Compare the scores by category, not only the average, since a change may help one group and hurt another. Release behind a flag to a small share, and keep the old version ready.

### How do you keep a chatbot from losing context after many turns?
Keep key facts in a structured state outside the chat, summarise older turns, retrieve when needed, and repeat important rules near the end. I test with scripted conversations of 30 to 50 turns that ask about something from turn 2.

### What is context engineering?
Managing the complete input as a limited budget. More is not better: irrelevant text lowers accuracy, raises cost and slows the answer. The question is always "what is the smallest set of information that makes the right answer likely?"

### How do you handle prompts in several languages?
Test each language with its own dataset written by speakers, not only translations. Check quality, tone, length limits, and safety rules, which are often weaker outside English.

### How do you version prompts?
In the repository beside the code, with an identifier logged in each request. A result can then always be traced to prompt, model and settings.

### How do you use prompts to generate test cases?
Give the requirement, the rules, the risk list, one example in our format, and ask for cases by technique: boundaries, negative, permissions. Ask for the **reason** for each case. Then I remove duplicates and invented requirements, and add what it missed. The time saved is in the first draft, and the judgement stays with me.

## Traps
- "Act as an expert" with no rules, format or examples.
- Putting API keys or private rules into the system prompt.
- Testing a prompt with three friendly examples.
- Long prompts that contradict themselves after a year of small additions.

## Lead angle
Set a rule: no prompt goes to production without an owner, a dataset of at least 50 cases with edge cases, and a recorded score. It is the same gate as for code, and it stops "I tried it twice and it looked good".
