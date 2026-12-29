---
title: Performance of AI systems
priority: 1
jd: Performance / load testing, GenAI / LLM
---
## Keywords to say
time to first token · time between tokens · tokens per second · streaming · concurrency · tokens per minute limit · prompt caching · semantic cache · batching · cost per answer · goodput · fallback model · GPU memory

## 30-second answer
An LLM request is long and its length varies, so one response time says little. I measure **time to first token**, **time between tokens**, total time and **tokens per second**, by input and output length. Limits are often **tokens per minute** and money, not requests. I load test with a realistic length mix, a simulated provider for our own code, and a small paid run for the real one, and I report **cost per successful answer** beside the latency.

## Learn
### Metrics
| Metric | Meaning | User feels |
|---|---|---|
| TTFT | Time to first token: queue + reading the prompt | "Is it working?" |
| Time between tokens | Speed of the stream | Smooth or jerky reading |
| Total time | TTFT + output tokens × time between tokens | Matters for agents and JSON |
| Throughput | Tokens per second, all users | Capacity |
| Goodput | Requests per second **within the target** | Useful capacity |
| Cost per answer | Input, output and tool tokens, with retries | The budget |

**Example:** TTFT 0.6 s, 400 output tokens, 20 ms each → 0.6 + 8 = **8.6 s**. Halving the output saves 4 s, while halving the TTFT saves 0.3 s. Short answers are the best optimisation.

{{code: llm_perf.py#measure}}

### Why reading is quick and writing is slow
Reading the prompt (**prefill**) processes all tokens in parallel and is limited by computing power. Writing (**decode**) goes one token at a time and is limited by memory speed. Servers mix requests in **continuous batches**: more throughput, but each user's stream becomes a little slower. That is the central trade-off to measure.

### Agents multiply
One user question may cause 8 model calls and 5 tool calls. If each step meets its limit in 95% of cases, all 13 do so in only 0.95¹³ = **51%** of tasks. So I set targets per **task**, and watch the number of steps.

### Ways to improve
| Action | Helps | Risk to test |
|---|---|---|
| Stream the answer | Perceived time | Errors in the middle of a stream |
| Shorter output and context | Time and cost | Lost quality |
| Prompt caching: stable part first | TTFT and cost | Changing text at the start breaks it |
| Semantic cache for similar questions | Everything | **Wrong answer for a similar question**, or another user's answer |
| Smaller model for easy cases | Time and cost | Wrong routing |
| Parallel tool calls | Total time | Order dependencies |

## Interview questions
### How is performance testing of an LLM application different?
Requests last seconds, not milliseconds; length varies widely; answers are streamed; limits are in tokens; each test costs money; and quality may fall under load, for example by fallback to a smaller model. So I measure tokens, cost and a quality sample in the same run.

### Which metrics would you report?
TTFT p50 and p95, time between tokens p95, total time by output length, error and rate-limit share, tokens per second, cost per successful answer, and the quality score on a sample under load.

### How do you load test without a huge bill?
Replace the provider with a stub that streams with realistic timing and errors. This tests everything we own: connections, queues, memory, timeouts. Then a short, small run against the real provider confirms the stub's numbers. Budget and stop limit are set before the start.

### How do you design the workload?
From production logs: distribution of input and output tokens, turns for each conversation, share of questions that use tools, and arrival rate. Using the same prompt each time is wrong, because prompt caching makes it unrealistically fast.

### What happens at the provider's rate limit?
Status 429, often with a wait time. The client must respect it, queue with a limit, tell the user, and maybe switch to another model. I test that retries do not multiply, and that one customer cannot use up the quota of all.

### How do you test streaming?
Measure the first chunk and the gaps between chunks. Break the connection in the middle: does the server stop generating, or go on costing money? Check proxies, since buffering turns a stream into one late block.

### How do you reduce the latency of a RAG or agent system?
Trace first, because often it is not the model: re-ranking, slow tools, or steps in sequence. Then fewer steps, parallel calls, shorter context, smaller model for simple steps, and caching. Each change is checked against quality on the golden set.

### How do you control cost?
A budget per request, user and day; limits on output and agent steps; alerts on cost per answer; and a dashboard by feature. I also test runaway cases: a loop must be stopped by the limit, not by the invoice.

### How do you monitor an LLM system in production?
Four groups: operation (latency, errors, limits), cost, quality (sampled scores, user feedback) and safety (blocked inputs, leaks). Each request has a trace with prompt version, model, tokens, passages and tool calls. OpenTelemetry has conventions for these fields.

### The provider is down. What should happen?
Timeout, circuit breaker, then a second model or provider, or an honest message. The fallback needs its own quality evaluation in advance, because a prompt tuned for one model may fail on another. I rehearse it as a game day.

### How do you size a self-hosted model?
Memory for the weights: parameters × bytes each. A model with 7 billion parameters needs about 14 GB at 16 bits, 3.5 GB at 4 bits. Then add memory for the context of each parallel request, the **KV cache**, which grows with length and concurrency and usually sets the limit. I then measure throughput within the latency target, step by step.

### How do you check a semantic cache?
Pairs that look similar but need different answers: "cancel order 11" and "cancel order 12", or "is it allowed" and "is it not allowed". Then two users with different rights. A wrong hit is a correctness and privacy defect, not a performance detail.

## Traps
- Reporting only the average total time.
- The same prompt for each virtual user.
- Forgetting that a faster, smaller model may be worse.
- Retrying a request of 30 seconds three times by default.

## Lead angle
Put three numbers in one table for each option: p95 latency, cost for 1,000 answers, quality score. Decisions about AI systems go wrong when each number comes from a different team in a different week.
