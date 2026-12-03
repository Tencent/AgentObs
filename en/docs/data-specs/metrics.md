# Metric definitions and calculation rules

> Defines the calculation conventions and SQL for request count, session count, tokens, TTFT, latency, errors, tool calls, cost, and other metrics. Intended for data analysis, dashboard development, and query writing; also answers "how is this console number computed?"

## Key takeaways

1. **Request count, request latency, and failure rate are all based on Root Spans**: Root = a Span whose `parentSpanID` is empty.
2. **Tokens are counted only on `chat` Spans and de-duplicated by `spanID`**; usage on agent Spans is an aggregated value and must not be added to chat.
3. **Trace-to-session mapping uses the Root Span's `gen_ai.session.id`**, to avoid mis-attribution of child Spans under concurrency.
4. **Failure detection is "dual-track"**: `statusCode = ERROR` or `finish_reasons` contains `error/aborted` (`length` is treated as truncation).
5. Time units: top-level `duration` is nanoseconds; `*_ms` in attributes are milliseconds; do not mix them.

## 1. Root Span

```sql
* | SELECT * WHERE "parentSpanID" = ''
```

- **Root detection**: `parentSpanID` is an empty string.
- **Multiple roots**: multiple Spans with an empty parent under the same traceID usually indicate a reporting-side bug; take the earliest `start` as the root.
- **Empty-shell Trace**: only entry/agent with no step/chat; counts as a normal Trace for requests, but tokens and model calls are 0.

## 2. Requests and sessions

### 2.1 Requests

| Metric | Convention |
|---|---|
| Request count | `COUNT(DISTINCT traceID)` on Root Spans |
| Request latency | Root `duration` (nanoseconds; display `/1e6` as ms) |
| Request failure | Root `statusCode = ERROR` |
| Attribution | Root's `service.name` |

### 2.2 Sessions

1. Each Trace belongs to exactly one Session: take the Root Span's `gen_ai.session.id`.
2. If the root has no session.id, take the most frequent session.id in that Trace; if still empty, fall into "(no session)".

```sql
* | SELECT CAST("attribute.gen_ai.session.id" AS varchar) AS session_id,
  COUNT(DISTINCT traceID) AS traces,
  MIN(start) AS first_start,
  MAX("end") AS last_end
WHERE "parentSpanID" = ''
GROUP BY session_id
ORDER BY last_end DESC
LIMIT 50
```

| Session metric | Convention |
|---|---|
| Turn count | Number of Traces in the session (or de-duplicated `gen_ai.turn.id`) |
| Session latency | `max(end) - min(start)` of Root Spans in the session, including user think time |
| Session tokens / cost | De-duplicated token sum of chat Spans within the session |
| Session error count | Number of Root Spans in the session that are ERROR |

## 3. Token counting and de-duplication

### 3.1 Counting scope

| Rule | Description |
|---|---|
| Only chat Spans | `gen_ai.span.kind='chat'`; for Langfuse, `observation.type='generation'` |
| Exclude agent Spans | `gen_ai.usage.*` on agent is the aggregate of all chats in this turn |
| De-duplicate by spanID | The same chat may have request/response rows; take MAX of each usage field by spanID first, then sum |

```sql
* | SELECT SUM(in_tok) AS in_tok, SUM(out_tok) AS out_tok,
  SUM(cr) AS cache_read, SUM(cw) AS cache_write, SUM(rs) AS reasoning
FROM (
  SELECT spanID,
    MAX(try(CAST("attribute.gen_ai.usage.input_tokens" AS bigint))) AS in_tok,
    MAX(try(CAST("attribute.gen_ai.usage.output_tokens" AS bigint))) AS out_tok,
    MAX(try(CAST("attribute.gen_ai.usage.cache_read.input_tokens" AS bigint))) AS cr,
    MAX(try(CAST("attribute.gen_ai.usage.cache_creation.input_tokens" AS bigint))) AS cw,
    MAX(try(CAST("attribute.gen_ai.usage.reasoning_output_tokens" AS bigint))) AS rs
  FROM log
  WHERE "attribute.gen_ai.span.kind" = 'chat'
  GROUP BY spanID
)
```

### 3.2 Total tokens

```text
total = COALESCE(NULLIF(Σ total_tokens, 0),
                 max(0, Σin − Σcache_read − Σcache_write) + Σcache_read + Σcache_write + Σout + Σreasoning)
```

Prefer the reported `total_tokens`; when all are missing, fall back to input + output + reasoning.

## 4. Cache tokens

| Field | Meaning |
|---|---|
| `gen_ai.usage.cache_read.input_tokens` | Input tokens that hit the provider cache |
| `gen_ai.usage.cache_creation.input_tokens` | Input tokens written to the cache |

- This spec requires `input_tokens` to **already include** cache reads/writes; reporters must convert raw usage where "input excludes cache" before writing.
- Cache-miss input = `input_tokens − cache_read − cache_creation`, floored at 0.
- Cache hit rate = `Σcache_read / Σinput_tokens` (chat Spans only; not shown when the denominator is 0).

## 5. Time To First Token (TTFT)

| Item | Convention |
|---|---|
| Field | `gen_ai.response.time_to_first_token_ms` on chat Spans (ms) |
| Statistics | Only count chats where the field exists and is > 0; take AVG and P50/P90/P99 per model |
| Missing | Non-streaming calls and unsupported integrations do not produce TTFT; treat as "not counted", never as 0 |

```sql
attribute.gen_ai.span.kind:"chat" | SELECT "attribute.gen_ai.request.model" AS model,
  AVG(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double))) AS avg_ttft_ms,
  APPROX_PERCENTILE(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)), 0.9) AS p90_ttft_ms
WHERE try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)) > 0
GROUP BY model
```

Recommended output rate (tokens/sec): `output_tokens / ((chat_duration_ms − ttft_ms) / 1000)`; without TTFT, `output_tokens / (chat_duration_ms / 1000)`.

## 6. Latency

| Metric | Convention |
|---|---|
| Request latency | Root Span `duration/1e6` (ms) |
| Model call latency | chat Span `duration`; fall back to `gen_ai.chat.duration_ms` when 0 |
| Tool latency | tool Span `duration`; fall back to `gen_ai.tool.call.duration_ms` when 0 |
| ReAct turn latency | step Span `duration` |

Note: "average latency across all Spans" mixes entry, chat, and tool and has no business meaning; request latency should only look at Root.

## 7. Failure determination

| Value | Meaning |
|---|---|
| `ERROR` | Failure |
| `2` | Legacy numeric status, equivalent to ERROR |
| `OK` | Success |
| `UNSET` | Unset; treated as success (OTLP channel success is UNSET) |

Always write `statusCode IN ('ERROR','2')` in queries.

| Metric | Convention |
|---|---|
| Failed requests / failure rate | ERROR-rooted Traces / requests |
| Share of error traces | Traces with any ERROR Span / requests |
| Error Span count | `COUNT(DISTINCT spanID)` where ERROR |
| Model call error | chat is ERROR, or `finish_reasons` contains `error` |
| Tool error | tool is ERROR, or `gen_ai.tool.error.type` exists |

Note: the page's "error count" and "failed request count" should be named distinctly to avoid dividing Span-level errors by request count, which could produce a "failure rate" over 100%.

## 8. Call counts

| Metric | Recommended convention |
|---|---|
| Tool call count | `COUNT(DISTINCT spanID)` where `span.kind='tool'` |
| Model call count | `COUNT(DISTINCT spanID)` where `span.kind='chat'` |
| Skill call count | tool Spans where `tool.name` is a Skill and arguments have a value |
| MCP tool | `tool.name` starts with `mcp__`, or `tool.type='mcp'` |
| ReAct turns | `MAX(gen_ai.react.round)` per Trace; turns > 10 can signal a suspected loop |

## 9. Cost calculation

Compute per chat Span and sum (unit price: yuan per million tokens):

```text
cost = (input − cache_read − cache_creation) × input price
     + cache_read × cache-read price
     + cache_creation × cache-write price
     + output × output price
```

- Match the price table by `gen_ai.request.model`; if missing, try `gen_ai.response.model`.
- Models without a price are marked "not configured", excluded from the total, and noted on the page.
- With no price fields, report tokens only and never derive an amount.

## 10. First input and last output

| Item | Source | Extraction rule |
|---|---|---|
| Input | Root (entry) `gen_ai.input.messages` | Concatenate `content` of `parts[]` with `type='text'`, the last `role='user'` entry |
| Output | Root (entry) `gen_ai.output.messages` | The last `role='assistant'` entry |
| No entry | agent Span input/output | — |

Session level: first input = the input of the Trace with the earliest Root `start`; last output = the output of the Trace with the latest Root `end`.

## 11. Missing-field handling

| Field | Handling when missing |
|---|---|
| `gen_ai.usage.*` | Sum as 0; exclude the Span from averages; use `try(CAST(...))` to avoid type errors |
| `total_tokens` | Fall back to input + output |
| `cache_*` | Treat as 0; do not show hit rate when denominator is 0 |
| `request.model` | Fall back to `response.model`; still missing → `unknown` |
| `time_to_first_token_ms` | Exclude from TTFT statistics, never 0 |
| `duration = 0` (leaf) | Fall back to `*_duration_ms`; still missing → exclude from latency statistics |
| `session.id` | Fall into "(no session)", never merge |
| `agent.name` | Fall back to `gen_ai.agent.type`, then `service.name` |

## 12. Metric quick reference

| Metric | Scope | Formula |
|---|---|---|
| Requests | Root | `COUNT(DISTINCT traceID)` |
| Request latency P50/P90/P99 | Root | `APPROX_PERCENTILE(duration/1e6, p)` |
| Request failure rate | Root | ERROR Traces / requests |
| Sessions | Root | `COUNT(DISTINCT CAST(session.id AS varchar))` |
| Model calls | chat | `COUNT(DISTINCT spanID)` |
| Input/output/total tokens | chat, de-duplicated by spanID | Section 3 |
| Cache hit rate | chat | `Σcache_read / Σinput` |
| TTFT | chat, field > 0 | AVG / percentiles |
| Tool calls / failure rate | tool | `COUNT(DISTINCT spanID)` / ERROR share |
| Average ReAct turns | step or chat | Average of per-Trace `MAX(react.round)` |
| Cost | chat | Section 9 |
