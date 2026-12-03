# Core concepts: object model and Span types

> Explains how AgentObs describes agent execution with objects such as application / service / agent / session / turn / trace / span, and how Spans are typed, plus key fields and metric conventions. Intended for those doing data validation, writing queries, building SDKs, and designing the product.

## Key takeaways

1. Users only need to create an "Application"; services, agents, sessions, turns, traces, spans, LLM calls, tool calls, and users are all derived from reported data.
2. Uses a **per-turn Trace model**: each user interaction (turn) produces one independent Trace; multiple Traces of the same session are linked by `gen_ai.session.id`.
3. Spans are classified semantically into `entry / session / agent / step / chat / tool` (six core types) and `chain / retriever / rerank` (optional LangChain/RAG types), distinguished by `attribute.gen_ai.span.kind`.
4. The Trace tree expands along "entry → agent → ReAct turn → model/tool call"; sub-agents hang under the tool call that triggered them.
5. Physical shape: each Span is stored as one log record; chain-structure fields are top-level, business semantics live inside `attribute` (a JSON string).

## 1. Object overview

| Object | Meaning | How it is produced | Key fields / identifiers |
|---|---|---|---|
| Application | An independent workspace and permission boundary for data isolation, permission isolation, quota, and billing | Created by the user (the only object to create) | AppID; bound logset and log topic |
| Service | Service name declared by the reporter; primary filter and aggregation dimension | Derived from reported data | `service.name` |
| Agent | A runnable agent that executes and is attributed | Derived from reported data | `gen_ai.agent.name` / `gen_ai.agent.id` |
| Session | A multi-turn conversation or task context | Derived from reported data | `gen_ai.session.id` |
| Turn | One "user question → agent final answer" round within a session | Derived from reported data | `gen_ai.turn.id` |
| Trace | The complete call chain of one request or task | Derived from reported data | `traceID` |
| Span | One step in a Trace, with parent-child relations | Derived from reported data | `spanID`, `parentSpanID`, Span type |
| LLM Call | One model call, i.e. an LLM (chat) Span | Derived from reported data | Model name, tokens, `finish_reasons`, TTFT |
| Tool Call | One tool call, i.e. a TOOL Span | Derived from reported data | Tool name, `call.id`, arguments, result, error type |
| User | The end user or the user of a coding agent | Carried at report time | `user.id`, `user.name` (independent) |
| Token / cost | Token usage and amount converted by unit price | Tokens come from reports; unit prices are configured in the console | `gen_ai.usage.*` × cost estimate unit price |

## 2. Object relationships

```text
Application (created by user; a dedicated log topic under a logset)
 └─ Service (service.name; primary filter dimension)
     └─ Session (gen_ai.session.id; multi-turn conversation)
         └─ Turn (one Q&A; usually 1 turn = 1 Trace)
             └─ Trace (traceID)
                 └─ ENTRY   enter_application         application entry (root Span)
                     └─ AGENT  invoke_agent {name}     one agent execution
                         └─ STEP  react round_N        one ReAct think-act cycle
                             ├─ LLM   chat {model}     model call → LLM Call
                             └─ TOOL  execute_tool {tool}  tool call → Tool Call
User (user.id / user.name) spans across sessions and traces as a filter/attribution dimension
```

## 3. Span types

| Span type | `gen_ai.operation.name` | Meaning | Typical data |
|---|---|---|---|
| ENTRY | `enter_application` | Application entry, Trace root | Entry type, platform, first input / last output |
| SESSION | `session` | Session container | Session key (reported by some integrations) |
| AGENT | `invoke_agent` | One agent execution | Agent name, round count, tool call count, aggregated tokens |
| STEP | `react` | One ReAct cycle | `gen_ai.react.round`, this round's finish reason |
| LLM | `chat` | One model call | Model, input/output/cache tokens, `finish_reasons`, TTFT, raw messages |
| TOOL | `execute_tool` | One tool call | Tool name, arguments, result, latency, error type |
| CLIENT / SERVER / DB / MQ | — | Agent outbound calls, called services, databases, message queues | HTTP requests, SQL, message bodies (planned) |

## 4. Key fields

| Group | Field | Purpose |
|---|---|---|
| Chain structure | `traceID`, `spanID`, `parentSpanID`, `name`, `statusCode`, `statusMessage`, `start`, `end`, `duration` | Reconstruct the Span tree, compute latency, filter failures |
| Type & attribution | Span type field, `service.name`, `gen_ai.agent.name`, `gen_ai.session.id`, `user.id`, `user.name` | Group, filter, attribute |
| Model | `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.response.finish_reasons`, `gen_ai.response.time_to_first_token_ms` | Model-dimension analysis, hidden-failure detection, TTFT |
| Token | `gen_ai.usage.input_tokens`, `output_tokens`, `total_tokens`, `cache_read.input_tokens`, `cache_creation.input_tokens` | Cost and cache efficiency |
| Messages | `gen_ai.input.messages`, `gen_ai.output.messages` | Conversation replay, Trace detail input/output |
| Tool | `gen_ai.tool.name`, `gen_ai.tool.call.id`, `gen_ai.tool.call.arguments`, `gen_ai.tool.call.result`, `gen_ai.tool.error.type` | Tool statistics and troubleshooting |
| ReAct | `gen_ai.react.round`, `gen_ai.agent.step_count`, `gen_ai.agent.tool_call_count` | Reasoning depth, loop detection |

Physical shape: each Span is stored as one log record; chain-structure fields are top-level, semantic fields live inside `attribute`, and can be searched/aggregated after enabling JSON indexing, e.g. `"attribute.gen_ai.span.kind":LLM`.

## 5. Metric conventions (common pitfalls)

| Convention | Rule | Reason |
|---|---|---|
| Trace-to-session mapping | Use the `session.id` on the root Span (empty `parentSpanID`) | Under concurrency, a child Span may be mis-attached and carry another session's ID |
| Whole-request tokens | Use the AGENT root Span's `total_tokens`, or de-duplicated sum across LLM Spans | Avoids double counting from multi-level aggregation |
| Agent name | Resolve in order: `gen_ai.agent.name` → parse `invoke_agent {name}` → framework-specific field → fallback to `service.name` | `agent.name` is often missing or fixed to `main`, so it is not a good primary filter |
| Failure | `statusCode = ERROR`, or `finish_reasons` contains `error` / `aborted` (`length` is treated as truncation) | Covers hidden failures |
| User | User ID and User Name are handled separately, not merged into a single "user" | They are not guaranteed to map one-to-one |
| Cost | Frontend converts in real time as "(input − cache read) × input price + cache read × cache price + output × output price" | OTel has no cost field; models absent from the price table show ¥0 |

## 6. Glossary

- **TTFT (Time To First Token)**: latency from request sent to first token returned, in milliseconds; field `gen_ai.response.time_to_first_token_ms`.
- **ReAct turn**: the number of "think-act" cycles an agent runs; field `gen_ai.react.round`.
- **Dual-track detection**: failure detection checks both the chat Span's `finish_reasons` and the tool Span's `error.type`, so hidden failures are not missed by relying on status codes alone.
