---
title: MCP and tool calling
priority: 1
jd: MCP / tool calling, Agentic AI / agents
---
## Keywords to say
function calling · JSON schema · host, client, server · tools, resources, prompts · stdio and Streamable HTTP · stateless · contract test · idempotent · least privilege · tool description as prompt · structured error

## 30-second answer
**Tool calling** lets a model ask for a function: it returns a tool name and arguments, **my code** checks and runs it, and the result goes back to the model. The model never runs anything itself. **MCP**, the Model Context Protocol, is an open standard for offering such tools and data, so that one server works with many AI applications. I test an MCP server like any API, meaning contract, permissions, errors and load, and add one new layer: does the model **choose** and **use** the tools correctly?

## Learn
{{diagram: mcp}}

### Tool calling, step by step
1. The application sends the question and the list of tools with their schemas.
2. The model answers with `get_order` and `{"order_id": "17"}`.
3. The application validates the arguments, checks the rights, and runs the function.
4. The result is added to the conversation.
5. The model answers, or asks for another tool.

### MCP parts
| Part | Role |
|---|---|
| **Host** | The AI application: chat, editor, agent |
| **Client** | Inside the host, one connection for each server |
| **Server** | Offers tools, resources and prompts |
| **Tool** | An action, chosen by the **model** |
| **Resource** | Data to read, chosen by the **application** |
| **Prompt** | A template, chosen by the **user** |

Transports: **stdio** for a local process, **Streamable HTTP** for a remote one.

### A call on the wire
```json
{"jsonrpc": "2.0", "id": 2, "method": "tools/call",
 "params": {"name": "get_order", "arguments": {"order_id": "17"},
   "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
             "io.modelcontextprotocol/clientCapabilities": {}}}}

{"jsonrpc": "2.0", "id": 2,
 "result": {"resultType": "complete", "isError": false,
            "content": [{"type": "text", "text": "Order 17: paid"}]}}
```

### What changed in the 2026-07-28 version
- **Stateless**: the start-up handshake and the session ID are gone. Each request carries its version and capabilities.
- `server/discover` returns the supported versions and capabilities. Servers must offer it, clients may skip it.
- A version that the server does not know gives error `-32022` with the list of supported ones.
- A server that needs more input answers `input_required`, and the client repeats the call with the answers. The server no longer sends its own requests.
- Long-running tasks moved to an extension. Roots, sampling and logging are deprecated.

Many servers still use older versions, so mention which version you worked with.

### Two kinds of error
| | Protocol error | Tool error |
|---|---|---|
| Form | JSON-RPC `error` with a code | Normal result with `isError: true` |
| Example | Unknown tool, missing field: `-32602` | "Date must be in the future" |
| Who can fix it | The developer | The **model**, by trying again with better arguments |

{{code: mock_mcp.py#server}}

## Interview questions
### What is function calling, and how does it work?
Use the five steps. Stress that the model only **proposes** a call. The application decides, and that is where validation and permission belong.

### What is MCP, and which problem does it solve?
Without a standard, each AI application needs its own connector for each system: M × N pieces of work. With MCP it is M + N. It standardises how tools and data are described, listed and called.

### Tools, resources and prompts: what is the difference?
Who controls them. Tools are called by the model, resources are attached by the application, and prompts are picked by the user. A side effect belongs only in a tool.

### MCP or a normal REST API?
MCP normally sits **on top of** the API. REST is for programs written by people who read documentation. MCP adds descriptions and schemas that a model can discover and use. If only my own code calls the function, MCP adds nothing.

### How do you test an MCP server?
1. **Contract:** list the tools, validate the schemas, compare with the last release.
2. **Function:** valid and invalid arguments, empty and large results.
3. **Errors:** the two kinds are used correctly, and messages help the model.
4. **Security:** another user's data, missing rights, injection in tool results.
5. **Performance:** latency, timeouts, limits.
6. **With a model:** 20 requests per tool, checking the choice and the arguments.

### What makes a good tool?
One clear purpose, a name with a verb, a description that says **when to use it and when not**, few and strict parameters, small results, and safe repetition. Models confuse similar tools, so 10 clear ones beat 60 generated from an API.

### How do you set permission limits for tools?
The server acts with the rights of the **user**, checked on each call. Read and write tools are separate, write tools ask for approval, amounts have limits. Hints such as "read only" in the tool's description are information, not protection, since a server can claim anything.

### The MCP server is slow or returns broken data. What should happen?
Timeout, a clear error to the model, limited retries only where repeating is safe, and the answer tells the user what could not be done. The agent must not invent the missing result. I test exactly that with a mock server.

### A response is lost. May the client call again?
Only when the tool is safe to repeat. The action may already have been done. So write tools take an idempotency key, or the client first reads the state.

### How do you know whether the model should use a tool or its own knowledge?
Rule: current, private, exact or calculated facts → tool. General explanation → own knowledge. The dataset holds both kinds, and I count wrong calls and missing calls separately.

### What are the security risks of MCP servers from others?
The tool description is text that the model reads, so it can contain hidden instructions. It can also change after approval. Counter: trusted sources, pinned versions, review of descriptions, an alert when they change, minimal rights, and a sandbox for local servers.

### How does authorisation work for remote servers?
Based on OAuth 2.1: the client gets a token meant for **this** server, and the server must check that. It must not pass the user's token on to other systems. Tests: expired token, token for another server, missing scope.

### How many tools are too many?
There is no fixed number. Accuracy falls as similar tools are added, and each description costs tokens in every request. I measure the choice accuracy as tools are added. If it drops: merge, group, or load tools on demand.

## Traps
- "The model executes the function."
- One tool that takes free SQL or shell text.
- Returning a stack trace, or 5 MB of JSON, to the model.
- Describing the old handshake as if it were still in the newest version.

## Lead angle
Treat tool definitions as a public interface: owner, version, review, and contract test in CI. A changed sentence in a description can break an agent as surely as a renamed field breaks an API client.
