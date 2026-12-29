---
title: LLM basics
priority: 1
jd: GenAI / LLM
---
## Keywords to say
token · embedding · transformer · attention · context window · temperature · top-p · next-token prediction · pre-training and fine-tuning · hallucination · non-deterministic · inference · knowledge cutoff

## 30-second answer
A large language model predicts the **next token** again and again. Text is split into tokens, tokens become vectors, and transformer layers use **attention** to decide which earlier tokens matter for the next one. It has no database of facts, only patterns learned in training, so it can sound sure and be wrong. For a tester two things matter most: output **varies**, so I test properties and scores rather than exact text, and quality depends on the **context** it is given.

## Learn
{{diagram: llm}}

### Words you need
| Term | Plain meaning | Why a tester cares |
|---|---|---|
| Token | A piece of a word, roughly ¾ of an English word | Cost, speed and limits are counted in tokens |
| Embedding | A list of numbers that holds meaning | Similar texts are close together: the basis of search |
| Context window | Everything the model can see at once: instructions, history, documents, answer | Old content falls out or is ignored |
| Parameters or weights | Numbers learned in training | A new version means new behaviour |
| Inference | Using the model | Latency and cost |
| Hallucination | Fluent, confident and unsupported | The main quality risk |
| Knowledge cutoff | Training data ends at a date | Newer facts must be supplied |

### Attention in one paragraph
In "The trophy did not fit in the case because **it** was too big", attention gives "trophy" a high weight when the model processes "it". Each token asks a question (query), compares it with what the others offer (key), and takes a weighted mix of their content (value). Several heads do this at the same time for different relations. The work grows with the **square** of the length, which is one reason long context is slow and costly.

### Temperature and top-p
The model gives a score to each possible next token. **Temperature** sharpens or flattens the choice, and **top-p** keeps only the smallest group of tokens whose probabilities add up to p.

{{code: sampling.py#softmax}}

| Scores 2.0, 1.0, 0.1 | First token | Second | Third |
|---|---:|---:|---:|
| Temperature 0.2 | 99.3% | 0.7% | 0.0% |
| Temperature 1.0 | 65.9% | 24.2% | 9.9% |
| Temperature 2.0 | 50.2% | 30.4% | 19.4% |

**Temperature 0 does not guarantee identical answers.** Parallel arithmetic, batching with other requests and silent model updates can still change the output.

### How a model is made
Pre-training on a huge text collection → instruction tuning on examples → preference tuning with human or automatic feedback → then used through prompts. **Fine-tuning** adds your own examples. **Distillation** trains a small model to copy a large one. **Quantisation** stores weights with fewer bits, for speed and memory at some loss of quality.

## Interview questions
### Explain an LLM to a non-technical person.
"It is a very well-read autocomplete. It has seen a huge amount of text and continues yours in the most plausible way. It does not look facts up unless we connect it to a source, so we give it the right documents and check what it says."

### What is a token, and why does it matter?
The unit the model reads and writes. Price, speed and limits are counted in tokens. Other languages and code may need more tokens for the same meaning, so I include them in tests of cost and length limits.

### What are embeddings used for?
Turning text into vectors so that similar meaning is near. Uses: semantic search in RAG, grouping similar defects, finding duplicate test cases, and scoring whether an answer is close to a reference.

### What is a context window? What happens when it is full?
The maximum number of tokens in one call, input and output together. When it is full, the application must cut, summarise or retrieve. Tests should cover long conversations: does the assistant still follow the first instruction after 50 turns?

### What is "lost in the middle"?
Models often use the beginning and end of a long context better than the middle. I test it by placing the same fact at the start, middle and end of a long input and comparing the accuracy.

### How does temperature affect your test plan?
At a low value I expect stable answers, but still check properties and not exact text. At a higher value I run each case several times and judge the **pass rate**. The tests must use the same settings as production.

### Why does the same prompt give different answers?
Sampling, small numeric differences in parallel hardware, batching, and changed model versions. So I pin the model version where possible, record all settings with each result, and use thresholds.

### Why do models hallucinate, and can it be removed?
They are trained to continue plausibly, and guessing is often rewarded more than "I do not know". It can be reduced, not removed: give sources, ask for citations, allow "not in the documents", check claims against the source, and keep a person in the loop for high-risk answers.

### Fine-tuning, RAG or prompting: when do you use each?
Prompting first, as it is the fastest. RAG when the model lacks **facts** that change or are private. Fine-tuning when it lacks a **behaviour or style** that examples can teach. Fine-tuning is a poor way to add facts, because they go stale and cannot be cited.

### What is a reasoning model?
A model trained to work through intermediate steps before answering. Better at mathematics, planning and code, but slower and more costly. I would use it where being wrong is expensive, and compare it with a normal model on my own test set.

### Are there designs other than the transformer?
Yes. State-space models such as Mamba and recurrent designs such as xLSTM process long sequences at a cost that grows linearly, not quadratically. Mixture-of-experts is a transformer variant that uses only some parts for each token, to save computation.

### Which LLMs have you used?
Answer honestly, and by task: "I used [model] for [task], compared it with [other] on 50 of our own examples, and chose by accuracy, latency and cost." The method is worth more than the names.

## Traps
- "It understands" or "it searches the internet". Say predicts, and connect sources explicitly.
- "Temperature 0 makes it deterministic."
- Quoting model names and prices from memory. They change within months.
- Treating a fluent answer as a correct one.

## Lead angle
Translate it into quality terms: an LLM is a dependency that is **unversioned by default, non-deterministic and confidently wrong**. That needs pinned versions, a scored regression set and monitoring, the same discipline we already apply to performance.
