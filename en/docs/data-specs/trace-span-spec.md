# Trace and Span field spec

> Describes the log format of Agent Trace data: top-level fields, resource/attribute fields, required/optional fields per Span type, and the mapping to OTel GenAI SemConv. Intended for writing Search & Analysis statements, building SDKs, data validation, and product design.

## Key takeaways

1. **One log record = one Span**. Top-level fields are OTLP-aligned (`traceID/spanID/parentSpanID/name/kind/start/end/duration/statusCode`, etc.); business semantics live in `attribute`, runtime environment in `resource`. In raw logs, `attribute`, `resource`, `links`, and `logs` are all JSON strings.
2. **Per-turn Trace model**: each user interaction (turn) produces one independent Trace; multiple Traces of the same session are linked by `gen_ai.session.id`; IDs form a prefix chain `session → turn ({sessionId}:t{N}) → step ({turnId}:s{N})`.
3. Span type is distinguished by `attribute.gen_ai.span.kind`, with 9 types: `entry / session / agent / step / chat / tool / chain / retriever / rerank`. The first 6 are core; the last 3 are optional LangChain/RAG types.
4. All Spans require 4 attributes: `gen_ai.span.kind`, `gen_ai.operation.name`, `gen_ai.session.id`, `gen_ai.turn.id`; chat and tool have additional type-specific required fields.
5. Field naming is based on OTel GenAI SemConv; unlike the Langfuse field system (`langfuse.*`), analysis statements for the same topic must first determine the integration method.

## 1. Data model

### 1.1 Physical structure

```text
Top-level fields (OTLP-aligned)
  traceID / spanID / parentSpanID / name / kind / start / end / duration
  statusCode / statusMessage / links / logs / traceState
resource (JSON string): service.name, host.name, deployment.environment.name ...
attribute (JSON string): gen_ai.span.kind, gen_ai.session.id, gen_ai.turn.id, gen_ai.request.model ...
```

- In OTLP, a Resource is shared by a batch of Spans; the server serializes it into each Span's `resource` field during OTLP conversion.
- After enabling JSON sub-field indexing on `attribute`, you can search and aggregate with `"attribute.gen_ai.request.model"`; unindexed sub-fields are read with `json_extract_scalar(attribute,'$."gen_ai.request.model"')`.

### 1.2 Per-turn Trace and ID chain

| ID | Format | Example | Description |
|---|---|---|---|
| `gen_ai.session.id` | Host-generated UUID/random string | `sess_a8f2e91b` | Cross-Trace linkage key |
| `gen_ai.turn.id` | `{sessionId}:t{N}` | `sess_a8f2e91b:t1` | N increments from 1 |
| `gen_ai.step.id` | `{turnId}:s{N}` | `sess_a8f2e91b:t1:s2` | N increments from 1 |
| `traceID` | 32 hex chars | `4bf92f3577b34da6a3ce929d0e0e4736` | Unique per turn |
| `spanID` | 16 hex chars | `00f067aa0ba902b7` | Unique per Span |

### 1.3 Span type table

| gen_ai.span.kind | Meaning | gen_ai.operation.name | OTLP kind | name format | Parent |
|---|---|---|---|---|---|
| `entry` | Application entry, turn root | `enter_application` | server | `enter_application` | none |
| `session` | Session wrapper | `session` | internal | `session` | none |
| `agent` | Agent executing this turn | `invoke_agent` / `invoke_subagent` | internal | `invoke_agent {agentName}` | entry / session / tool |
| `step` | One ReAct round | `react` | internal | `react round_{N}` | agent |
| `chat` | LLM call | `chat` | client | `chat {model}` | step / chain |
| `tool` | Tool call | `execute_tool` | client | `execute_tool {toolName}` | step / chain |
| `chain` | Orchestration pipeline node | `chain` | internal | `chain {runnableName}` | agent / step / chain |
| `retriever` | Document retrieval | `retrieval` | internal | `retrieval {retrieverName}` | step / chain |
| `rerank` | Document rerank | `rerank_documents` | internal | `rerank_documents {model}` | step / chain / retriever |

## 2. Top-level fields

| Field | Type | Required | Description | Validation rule |
|---|---|---|---|---|
| `traceID` | string | yes | Trace ID | `^[0-9a-f]{32}$` |
| `spanID` | string | yes | Span ID | `^[0-9a-f]{16}$` |
| `parentSpanID` | string | no | Parent Span ID; empty string for root | empty or 16 hex chars |
| `name` | string | yes | Human-readable name; format in 1.3 | non-empty |
| `kind` | string | yes | `internal` / `client` / `server` | lowercase |
| `start` | string | yes | Start time, Unix nanoseconds | 16–19 digit number |
| `end` | string | yes | End time, Unix nanoseconds | ≥ start |
| `duration` | string | no | Duration, nanoseconds | non-negative integer string |
| `statusCode` | string | yes | `OK` / `ERROR` / `UNSET` | legacy custom exporters wrote `2` for error |
| `statusMessage` | string | no | Error text | should have value on ERROR, often empty in practice |
| `links` | string | no | JSON array string, default `"[]"` | valid JSON |
| `logs` | string | no | Span Events JSON array string, default `"[]"` | valid JSON |
| `traceState` | string | no | W3C TraceState, default empty string | — |
| `resource` | string | yes | Resource JSON string, must contain `service.name` | valid JSON |
| `attribute` | string | yes | Span attribute JSON string, must contain `gen_ai.span.kind` | valid JSON |

Time and units:

- Top-level `start/end/duration` are always **nanoseconds**; display milliseconds with `duration/1000000`.
- `*_ms` in attributes (`gen_ai.chat.duration_ms`, `gen_ai.tool.call.duration_ms`, `gen_ai.response.time_to_first_token_ms`) are **milliseconds**; do not mix with top-level.
- If a host only emits a completion event for a leaf Span, back-fill `start = end - duration` using `*_duration_ms`; if back-fill is impossible, `end = start` and `duration = "0"`, where 0 means "unknown" rather than "instantaneous".

## 3. resource fields

All Spans in a Trace share the resource.

| Field | Required | Description | Example |
|---|---|---|---|
| `service.name` | yes | Service name | `codebuddy`, `deepseek-harness` |
| `service.version` | no | Business service version | `1.0.7` |
| `service.instance.id` | no | Service instance ID | `codebuddy@<host>:<pid>` |
| `host.name` / `host.ip` | no (recommended) | Host name / IP | `<hostname>` |
| `process.pid` / `process.runtime.name` / `process.runtime.version` | no | Process and runtime | `python` / `3.11.0` |
| `telemetry.sdk.name` / `.language` / `.version` | no | Reporting SDK info | `tencentcloud-cls-sdk-langchain` |
| `deployment.environment.name` | no (recommended) | Deployment environment | `prod` |
| `cloud.provider` / `cloud.region` | no | Cloud provider / region | `tencent_cloud` / `ap-guangzhou` |
| `os.type` / `os.version` | no | Operating system | `linux` |

Notes:

- `service.name`, `host.name` belong in resource, not attribute; user, session, model, and other business fields live in attribute.
- Some SDKs write their own version into `service.version`; the semantic meaning should be the business version.

## 4. Common attribute fields

| Field | Required | Applies to | Description |
|---|---|---|---|
| `gen_ai.span.kind` | yes | all | See 1.3 |
| `gen_ai.operation.name` | yes | all | Must map one-to-one to span.kind |
| `gen_ai.session.id` | yes | all | Session ID, non-empty |
| `gen_ai.turn.id` | yes | all | Prefixed with session.id + `:t` + positive integer |
| `gen_ai.step.id` | step/chat/tool required | see left | Prefixed with turn.id + `:s` + positive integer |
| `gen_ai.user.id` | no | all | User ID |
| `gen_ai.user.name` | no | all | User name |
| `gen_ai.agent.type` | agent required | agent | `codebuddy`, `workbuddy`, `claude-code`, `deepseek-harness`, `eino`, `spring-ai`, etc. |
| `gen_ai.system` | no | chat etc. | Model vendor: `anthropic`/`openai`/`deepseek`/`tencent`, etc. |
| `gen_ai.provider.name` | no | chat etc. | Actual provider, commonly `anthropic`, `unknown` |

## 5. Fields per Span type

Common required fields (Section 4) are not repeated.

### 5.1 entry

| Field | Required | Description |
|---|---|---|
| `gen_ai.entry.type` | no | `cli` / `ide` / `gateway` / `api` |
| `gen_ai.entry.platform` | no | `terminal` / `vscode` / `jetbrains` |
| `gen_ai.input.messages` | no | This turn's raw user input |
| `gen_ai.output.messages` | no | The agent's final answer |

entry input/output is the data source for "first input / last output".

### 5.2 agent

| Field | Required | Description |
|---|---|---|
| `gen_ai.agent.type` | yes | Agent type |
| `gen_ai.agent.name` | yes | `main` or sub-agent name |
| `gen_ai.agent.id` | no | Agent instance ID |
| `gen_ai.agent.message_count` | no | LLM call count in this turn (aggregate) |
| `gen_ai.agent.tool_call_count` | no | Tool call count in this turn (aggregate) |
| `gen_ai.usage.input_tokens` / `output_tokens` / `total_tokens` | no | Sum over child chats |
| `gen_ai.usage.cache_read.input_tokens` / `cache_creation.input_tokens` | no | Sum over child chats |
| `gen_ai.usage.reasoning_output_tokens` | no | Sum over child chats |
| `gen_ai.agent.scope` | no | Fixed to `subagent` for sub-agents |
| `gen_ai.subagent.parent_tool_call.id` | no | Parent `gen_ai.tool.call.id` that triggered the sub-agent |
| `gen_ai.input.messages` / `gen_ai.output.messages` | no | First user input / final answer |

Sub-agents hang under the parent turn's tool Span, with `operation.name=invoke_subagent` and `gen_ai.agent.scope=subagent`. Tokens on an agent Span are aggregates; adding them to chat Spans double counts.

### 5.3 step

| Field | Required | Description |
|---|---|---|
| `gen_ai.step.id` | yes | `{turnId}:s{round}` |
| `gen_ai.react.round` | yes | Round number, starting from 1 |
| `gen_ai.react.finish_reason` | yes | `tool_calls` / `stop` / `error` / `max_rounds` |
| `gen_ai.react.thought` | no | This round's reasoning text |
| `gen_ai.react.observation` | no | This round's observation |

### 5.4 chat

| Field | Required | Description |
|---|---|---|
| `gen_ai.step.id` | yes | Owning step |
| `gen_ai.request.model` | yes | Request model name |
| `gen_ai.response.finish_reasons` | yes | Array; elements: `stop` / `tool_calls` / `end_turn` / `length` / `cancelled` / `content_filter` / `error` |
| `gen_ai.usage.input_tokens` | yes | Input tokens (≥0), including cache reads/writes |
| `gen_ai.usage.output_tokens` | yes | Output tokens (≥0) |
| `gen_ai.input.messages` or `gen_ai.input.messages_delta` | yes (one of) | Full or incremental input |
| `gen_ai.output.messages` | yes | Output messages |
| `gen_ai.response.model` / `gen_ai.response.id` | no | Actual response model / response ID |
| `gen_ai.response.time_to_first_token_ms` | no | Time To First Token (ms) |
| `gen_ai.usage.total_tokens` | no | Total tokens |
| `gen_ai.usage.cache_read.input_tokens` / `cache_creation.input_tokens` | no | Cache hit / write tokens |
| `gen_ai.usage.reasoning_output_tokens` | no | Reasoning output tokens |
| `gen_ai.chat.duration_ms` | no | LLM call latency (ms) |
| `gen_ai.request.temperature` / `top_p` / `max_tokens` | no | Model request parameters |

### 5.5 tool

| Field | Required | Description |
|---|---|---|
| `gen_ai.step.id` | yes | Owning step |
| `gen_ai.tool.name` | yes | Tool name; MCP tools often have an `mcp__{server}__` prefix |
| `gen_ai.tool.type` | yes | `function` / `mcp` / `retrieval` |
| `gen_ai.tool.call.id` | yes | Call ID, matching the tool_call_id returned by the LLM |
| `gen_ai.tool.call.arguments` | yes | Arguments JSON |
| `gen_ai.tool.call.result` | yes | Return value |
| `gen_ai.tool.call.exec.id` | no | ID distinguishing multiple executions of the same call |
| `gen_ai.tool.call.duration_ms` | no | Tool execution latency (ms) |
| `gen_ai.tool.error.type` / `gen_ai.tool.error.message` | no | Tool-level error classification / message |
| `error.type` | no | OTel error type (on ERROR) |

Recommended `gen_ai.tool.error.type` values: `timeout`, `permission_denied`, `not_found`, `connection_error`, `validation_error`, `auth_error`, `rate_limit`, `execution_error`, `system_error`, `tool_error`. CLI tools can classify quickly by exit code: 124→timeout, 126→permission_denied, 127→not_found.

### 5.6 chain / retriever / rerank (optional)

| Span | Field | Required | Description |
|---|---|---|---|
| chain | `gen_ai.chain.name` | no | Runnable/Chain name |
| chain | `gen_ai.chain.input` / `.output` | no | Requires content capture enabled |
| retriever | `gen_ai.retrieval.query_text` | yes | Retrieval query text |
| retriever | `gen_ai.retrieval.documents.count` / `.duration_ms` | no | Document count / latency |
| rerank | `gen_ai.provider.name` / `gen_ai.request.model` | no (recommended) | cohere / jina / flashrank, etc. |
| rerank | `gen_ai.rerank.query_text` / `gen_ai.request.top_k` | no | Query / top_k |
| rerank | `gen_ai.rerank.input_documents.count` / `output_documents.count` | no | Input / output document count |

## 6. Message format

`gen_ai.input.messages` / `gen_ai.output.messages` are arrays:

```json
[
  {
    "role": "assistant",
    "parts": [
      {"type": "text", "content": "Refactor complete"},
      {"type": "reasoning", "content": "..."},
      {"type": "tool_call", "id": "call_001", "name": "read_file", "arguments": {"path": "a.py"}}
    ],
    "finish_reason": "tool_call"
  }
]
```

- `role`: `user` / `assistant` / `system` / `tool`; `finish_reason` exists only on assistant.
- `gen_ai.input.messages_delta`: incremental input, an alternative to full input, used to reduce size.

## 7. Content capture toggles

| Channel | Toggle | Default |
|---|---|---|
| OTel general | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` | SDK-dependent |
| LangChain SDK | Same, values `full` / `truncate` / `off` | SDK native `full`; the Skill defaults to `truncate` |
| chain input/output | `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental` | not captured |
| retriever / rerank documents | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true` | not captured |

Messages, tool arguments, and results may contain source code, commands, paths, and business data. Confirm capture scope and masking strategy before production integration.

## 8. Search syntax

```sql
-- JSON sub-field index enabled
attribute.gen_ai.span.kind:"chat" | SELECT "attribute.gen_ai.request.model" AS model, COUNT(*) AS cnt GROUP BY model

-- no index, use json_extract_scalar
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model, AVG(duration)/1000000 AS avg_ms GROUP BY model
```

## 9. Differences across integration methods

Different channels differ in `kind` casing, success status value (`OK` / `UNSET`), and whether a top-level `sessionID` exists. Write compatible queries, e.g. always use `statusCode IN ('ERROR','2')` for status. Langfuse-channel business attributes mostly use the `langfuse.*` prefix; sample the actual attribute names before analysis.

## 10. Sample data and schema

This spec ships with:

- JSON Schema: [`schemas/trace-span.schema.json`](../../../schemas/trace-span.schema.json) (machine-readable contract for the field spec; can be used with validators).
- Sample data: [`examples/traces/`](../../../examples/traces/) (sanitized entry/agent/step/chat/tool spans in decoded form; `full-trace.json` is a complete chain).

Validate samples from the repository root:

```bash
pip install jsonschema
python scripts/validate-samples.py
```

> Note: the Schema validates the decoded `attribute` / `resource` objects; in raw logs these two are JSON strings and must be decoded before validation.
