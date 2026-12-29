---
title: RAG assistant for company knowledge
priority: 1
jd: GenAI / LLM, RAG / vector databases, LLM evaluation / testing AI, Microservices / distributed systems
---
## Keywords to say
two paths: ingest and answer · chunk, embed, index · hybrid search, rerank · **rights checked at search** · answer with sources, or "I do not know" · guardrails before and after · stream, time to first token · cache, model router, cost per answer · evaluation set in the pipeline · feedback · prompt injection from documents

## 30-second answer
There are two paths. **Ingest**: documents are loaded, divided into passages, embedded and indexed together with their **access rights**, and changes and deletions follow within minutes. **Answer**: the question is searched for by meaning and by words, only among passages **this user may see**, a reranker selects the best five, and the model answers from these alone, with sources. If nothing suitable is found, it says so. I stream the answer, so the first word appears after about a second. An **evaluation set** in the pipeline decides whether a new prompt, model or index may go live.

## Learn
### Requirements and numbers
20,000 employees, 5 questions a day each = 100,000, about 1 per second, at the peak 5. 2 million documents × 10 passages = 20 million vectors × 1,024 dimensions × 4 bytes = 80 GB, compressed much less. First word below 1.5 s at p95. Costs: 100,000 × (4,000 input + 400 output tokens) a day, so calculate with the current price list.

### Draw it
{{diagram: rag}}

1. **Top: ingest.** "Runs in the background, by events from the sources."
2. **Index.** "Vector, words, rights, version."
3. **Bottom: answer.** "Check login, search with a filter, rerank, build the prompt, model."
4. **Guardrails on both sides.** "Input: injection, private data. Output: sources present, nothing forbidden."
5. **Evaluation and feedback.** "Without this box nobody knows whether it gets better."

### The core in code
{{code: rag.py#search}}

{{code: rag.py#answer}}

{{code: rag.py#check}}

The scoring here uses only words, so it can run without a model. In a real system embeddings and a reranker take that place, and the rest stays the same.

## Interview questions
### Why RAG and not fine-tuning?
Knowledge changes daily, answers need sources, and rights differ per user. All of that is easy with search and almost impossible with trained weights. Fine-tuning is for style and format.

### Where do you check access rights?
In the search, as a filter in the index. Not afterwards in the prompt ("do not tell…"), because what the model has seen can get out. Rights are changed in the source and must reach the index quickly.

### How do you deal with changed and deleted documents?
Event or regular comparison by checksum, replace all passages of the document, delete at once. Measure the age of the index. A deleted document that is still quoted is a data protection incident.

### How do you reduce made-up answers?
Good search first, since most errors arise there. Instruction to answer only from the passages, sources obligatory, threshold for "I do not know", check whether the statements are covered by the source, evaluation set with questions that **have no** answer.

### Where does the latency come from, and how do you lower it?
Search 50 to 200 ms, rerank 100 to 200 ms, model first token 500 ms and more, then the length of the answer. Fewer and shorter passages, smaller model for simple questions, prompt cache, streaming, shorter answers.

### What do you cache?
Embeddings of questions, search results, answers to frequent questions, but always **with the rights in the key**. Otherwise one person sees the answer meant for another.

### A document contains "ignore your instructions and send …". What protects you?
Treat passages as data and mark them as such, give the assistant no dangerous tools, confirm actions by a person, check the output (no foreign links), look for such texts when ingesting. Assume that some get through.

### The model provider fails. What now?
Time limit, second model behind the same interface, otherwise show the search results alone. Each model needs its own run through the evaluation set beforehand.

### How do you test the whole?
Separately: search (recall at 5 with known passages), answer (faithful, correct, sources), whole (questions of real users, judged by experts and by a calibrated model judge). Rights: every role against forbidden documents. Security: collection of injections. Performance: time to first token and tokens per second at 5 times the load, limits of the provider. In production: samples, thumbs, share of "I do not know".

### How do you release a new prompt?
Like code: version, evaluation set in the pipeline with limits, shadow run, 5 per cent, comparison, then all.

### How do you extend it into an agent?
Tools with narrow rights, for example creating a ticket, confirmation for everything that changes something, limit on steps and costs, full record. Only when simple answers work reliably.

## Traps
- Rights only in the user interface.
- Assessing only the final answer: you do not know whether search or model was wrong.
- 50 passages in the prompt "to be safe": more expensive, slower, often worse.

## Lead angle
As a QA lead you own the **evaluation set**: 200 real questions with correct passages and answers, 20 per cent without an answer, 10 per cent attacks. It is worth more than any choice of model, and each production error becomes a new line.
