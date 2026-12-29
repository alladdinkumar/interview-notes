---
title: RAG: retrieval-augmented generation
priority: 1
jd: RAG / vector databases
---
## Keywords to say
chunking · embedding · vector database · hybrid search · BM25 · re-ranking · top-k · grounding · citation · faithfulness · retrieval recall · index freshness · GraphRAG · agentic RAG

## 30-second answer
**RAG** gives the model the right documents at question time, so that answers are based on our own current data and can cite sources. **Offline**, documents are split into chunks, embedded and stored. **Online**, the question is embedded, the best chunks are found, usually by **hybrid** search with re-ranking, and the model answers from them. When an answer is wrong, I first ask whether **retrieval** or **generation** failed, because the fixes are completely different.

## Learn
{{diagram: rag}}

### The pipeline, and what goes wrong
| Step | Decision | Typical failure |
|---|---|---|
| Load | Which sources, tables, scans | Text lost from PDF tables |
| Chunk | Size, overlap, by heading | Answer split between two chunks |
| Embed | Which model, which language | Product codes and names match badly |
| Store | Filters, permissions | Old versions not deleted |
| Retrieve | Top-k, hybrid | Right document at position 12, but k = 5 |
| Re-rank | A second, more precise model | Added delay |
| Generate | Prompt, citations | Ignores context, or mixes sources |

### Chunking
Start with 300 to 500 tokens and 10 to 15% overlap, split at headings and paragraphs, and store title, section, date and permissions with each chunk. Small chunks find precisely but lose context. Large ones carry noise. Decide by measuring recall on your own questions.

### Why hybrid search
**Vector** search finds meaning: "cannot sign in" matches "login failure". **Keyword** search (BM25) finds exact text: error `E4012`, product names. Combine both lists by rank with **reciprocal rank fusion**: each document scores the sum of 1 ÷ (60 + rank).

{{code: rag.py#fusion}}

### RAG, long context or fine-tuning
| Need | Choose |
|---|---|
| Facts that change, sources, access rights | RAG |
| A few documents that always fit | Put them into the context directly |
| Style, format, special skill | Fine-tuning |
| Exact numbers from a database | A query tool, not RAG |

## Interview questions
### What is RAG, and why use it?
Answering from retrieved documents and not only from what the model learned. Benefits: current and private data, citations, access control, fewer hallucinations, and an update means changing a document, not training.

### Walk me through a RAG pipeline.
Use the diagram: load, chunk, embed, store. Then question, retrieve, re-rank, build the prompt, generate, cite, check. Name one design decision for each step.

### How do you choose the chunk size?
By experiment. Build 50 to 100 real questions with the known source passage. Try two or three sizes, and measure recall@k and answer correctness. Structure matters more than size: a table or a procedure should not be cut in half.

### What is re-ranking?
The first search is fast and rough, returning perhaps 50 candidates. A re-ranker reads question and chunk **together** and orders them precisely, and the best 5 go to the model. It improves precision at the cost of 50 to 300 ms. Add it when the right chunk is found but too low in the list.

### Vector search versus keyword search?
Vector for meaning and paraphrase, keyword for exact terms, codes and names. Production systems normally combine them.

### How do you debug a wrong RAG answer?
Look at the retrieved chunks. Correct passage **not there**: a retrieval problem, so check chunking, embedding, filters and k. Passage there but the answer is wrong: a generation problem, so check prompt, contradicting chunks and model. The document itself wrong or old: a content problem, and more common than people expect.

### How do you reduce hallucinations in RAG?
Better retrieval first. Then an instruction to answer only from the context and to say when it is missing, citations per claim, an automatic faithfulness check, and refusing when retrieval scores are low. Then measure the rate on unanswerable questions.

### How do you keep the index fresh?
Update on change by events or a schedule, stable document IDs so that new versions replace old ones, **delete** removed documents, and record the index time. I test it: change a document and check that the answer changes within the promised time.

### How do you enforce access rights?
Filter **before** the search by the user's permissions, stored with each chunk. Never ask the model to keep a secret it has already been given. Test with two users: the question whose answer only A may see must give B nothing, not even a hint that it exists.

### What if two documents contradict each other?
Prefer by rule: newer, official source. Show dates and sources in the context, and let the answer say that sources differ. Better still, fix the content. My dataset includes such pairs on purpose.

### How do you handle questions that need several documents?
Split the question into parts, search for each, then combine. This is where **agentic RAG** helps: the model decides what to search next. It costs more calls and needs a limit.

### What is GraphRAG?
Building a graph of entities and relations from the documents, and using it in retrieval. Good for "how are these connected" and for summaries over a whole collection. It is costly to build and to keep current.

### Which vector database would you choose?
If PostgreSQL is already there, start with its vector extension. A dedicated one makes sense at tens of millions of vectors, with strict latency or special filters. Compare recall at the needed latency, filtering, deletion, backup and cost. Approximate indexes trade recall for speed, so test recall after tuning.

### RAG or a very long context window?
Long context is simpler for a few documents. RAG is cheaper per question, faster, can cite and respects permissions, and works for collections that will never fit. They combine well: retrieve generously, then use a larger context.

## Traps
- Judging only the final answer, so you never know which half failed.
- Forgetting deletion. Removed documents that still answer questions are a legal problem.
- Using RAG for sums and counts. That is a database query.
- Tuning on five questions that you wrote yourself.

## Lead angle
Insist on two separate scores from the first week, retrieval recall and faithfulness. Teams that have only one "quality" number argue about prompts for months while the real defect is in the chunking.
