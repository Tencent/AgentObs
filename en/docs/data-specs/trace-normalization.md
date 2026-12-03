# Trace normalization

> Different frameworks and ecosystems use different field names for the same information. Agent Observability normalizes on write, unifying common Trace semantics into one field set for console display, search, and statistics.

## Key takeaways

1. Normalization only applies to applications whose integration type is Agent; Langfuse-type applications keep their native data format.
2. Supports OpenTelemetry GenAI, Langfuse, LangSmith, OpenInference, OpenLLMetry, and other reporting sources.
3. One application can use multiple reporting sources simultaneously; each is identified independently without affecting the others.
4. Normalization does not drop data, truncate content, or alter call-chain parent-child relations or latency.
5. Some original fields are unified to canonical names; continuing to use old field names may return no results.

## Normalization scope

| Information | Console presentation |
|---|---|
| Call type | Trace nodes are displayed and filtered by entry, agent, model call, tool call, retrieval, etc. |
| Input/output | Call details show each step's input and output |
| Token usage | Shown in call details and aggregated into application token statistics |
| Model | Model call nodes show the model used |
| Session and user | Multiple turns of the same session are linked and searchable by user |

## Field conversion examples

### Call type

The following examples unify a tool call into `gen_ai.span.kind=tool`:

| Report format | Reported value | Normalized value |
|---|---|---|
| OpenTelemetry GenAI | `gen_ai.operation.name=execute_tool` | `gen_ai.span.kind=tool` |
| Langfuse | `langfuse.observation.type=tool` | `gen_ai.span.kind=tool` |
| LangSmith | `langsmith.span.kind=tool` | `gen_ai.span.kind=tool` |
| OpenInference | `openinference.span.kind=TOOL` | `gen_ai.span.kind=tool` |
| OpenLLMetry | `traceloop.span.kind=tool` | `gen_ai.span.kind=tool` |

Model calls, agents, retrieval, and other types are unified the same way. For example, `openinference.span.kind=LLM` and `langfuse.observation.type=generation` both become `gen_ai.span.kind=chat`.

### Key semantic fields

| Information | Reported example | Normalized value |
|---|---|---|
| Model | `llm.model_name`, `langfuse.observation.model.name` | `gen_ai.request.model` |
| Input | `input.value`, `langfuse.observation.input` | `gen_ai.input.messages` |
| Output | `output.value`, `langfuse.observation.output` | `gen_ai.output.messages` |
| Input tokens | `llm.token_count.prompt`, `input` in Langfuse usage details | `gen_ai.usage.input_tokens` |
| Output tokens | `llm.token_count.completion`, `output` in Langfuse usage details | `gen_ai.usage.output_tokens` |
| Session | `session.id` | `gen_ai.session.id` |

### Complete example

A model call reported by OpenInference:

```json
{
  "openinference.span.kind": "LLM",
  "llm.model_name": "deepseek-v3",
  "input.value": "[{\"role\": \"user\", \"content\": \"Can order ORD-70007 be exchanged for a larger one?\"}]",
  "output.value": "{\"role\": \"assistant\", \"content\": \"Yes, the item can be exchanged with a 40 yuan price difference.\"}",
  "llm.token_count.prompt": 1423,
  "llm.token_count.completion": 286,
  "session.id": "session-001"
}
```

After normalization:

```json
{
  "gen_ai.span.kind": "chat",
  "gen_ai.request.model": "deepseek-v3",
  "gen_ai.input.messages": "[{\"role\": \"user\", \"content\": \"Can order ORD-70007 be exchanged for a larger one?\"}]",
  "gen_ai.output.messages": "[{\"role\": \"assistant\", \"content\": \"Yes, the item can be exchanged with a 40 yuan price difference.\"}]",
  "gen_ai.usage.input_tokens": 1423,
  "gen_ai.usage.output_tokens": 286,
  "gen_ai.session.id": "session-001"
}
```

## FAQ

| Question | Answer |
|---|---|
| Does normalization change raw data? | It only unifies field names; no data is dropped, content is not truncated, and the call chain is not rewritten |
| Why do some calls have no type? | The reported data has no call-type field, or the type is not yet supported; data is still written completely |
| Why can't I search by the original field name? | Some fields have been unified to canonical names after normalization; use canonical fields |
| What configuration is needed? | Agent-type applications normalize automatically on write; no extra configuration |
| Why is my Langfuse application not normalized? | Langfuse-type applications keep native fields; report to an Agent-type application if you need normalization |
