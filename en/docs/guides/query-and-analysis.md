# Query & analysis with SQL

> Collects common syntax, SQL templates, and known pitfalls for querying Agent Trace data in Search & Analysis. Intended for data analysis, console development, and troubleshooting.

## Key takeaways

1. Search syntax follows: `key:value`, uppercase `AND/OR/NOT`, `>` `<` comparison, `[a TO b]` range, `*` wildcard, `"phrase"`; analysis uses `|` to pipe SQL.
2. Business semantics live in `attribute` (a JSON string); with JSON sub-field indexes use `"attribute.gen_ai.span.kind"`, without indexes use `json_extract_scalar`.
3. Write status uniformly as `statusCode IN ('ERROR','2')`; tokens count only chat Spans and de-duplicate by spanID.
4. `IN` subqueries on JSON sub-fields can be unstable; add `CAST(... AS varchar)` on both sides and on the subquery's `GROUP BY/ORDER BY`.
5. Field conventions depend on integration method: AgentObs channels use `gen_ai.*`, Langfuse channels use `langfuse.*`; sample first before writing queries.

## 1. Search syntax

```text
# KV search
statusCode:ERROR
attribute.gen_ai.span.kind:"chat"
gen_ai.request.model:gpt-4o

# combination
status:ERROR duration:>5000 model:gpt-4o

# phrase / wildcard
name:"invoke_agent *"
gen_ai.tool.name:mcp__*
```

## 2. Common query templates

### 2.1 Requests and Traces

```sql
-- latest Trace overview
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10

-- root Span count (requests)
* | SELECT COUNT(DISTINCT traceID) AS requests WHERE "parentSpanID" = ''

-- failed requests
* | SELECT traceID, statusCode, statusMessage WHERE "parentSpanID" = '' AND statusCode IN ('ERROR','2')
```

### 2.2 Sessions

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

### 2.3 Tokens

```sql
-- tokens by model (chat de-duplicated)
* | SELECT "attribute.gen_ai.request.model" AS model,
  SUM(COALESCE("attribute.gen_ai.usage.total_tokens",
      COALESCE("attribute.gen_ai.usage.input_tokens",0) + COALESCE("attribute.gen_ai.usage.output_tokens",0))) AS total_tokens
WHERE "attribute.gen_ai.span.kind" = 'chat'
GROUP BY model
ORDER BY total_tokens DESC
```

### 2.4 Cost

```sql
-- cost = (input-cache read)×input price + cache read×cache-read price + output×output price
* | SELECT "attribute.gen_ai.request.model" AS model,
  SUM((COALESCE("attribute.gen_ai.usage.input_tokens",0)
       - COALESCE("attribute.gen_ai.usage.cache_read.input_tokens",0)
       - COALESCE("attribute.gen_ai.usage.cache_creation.input_tokens",0)) / 1000000.0 * 0.014
    + COALESCE("attribute.gen_ai.usage.cache_read.input_tokens",0) / 1000000.0 * 0.014
    + COALESCE("attribute.gen_ai.usage.output_tokens",0) / 1000000.0 * 0.06) AS cost
WHERE "attribute.gen_ai.span.kind" = 'chat'
GROUP BY model
```

### 2.5 Errors

```sql
-- error Spans by type
* | SELECT name, kind, COUNT(*) AS cnt WHERE statusCode IN ('ERROR','2') GROUP BY name, kind ORDER BY cnt DESC LIMIT 20

-- model call errors (hidden failures)
* | SELECT "attribute.gen_ai.request.model" AS model, COUNT(*) AS cnt
WHERE "attribute.gen_ai.response.finish_reasons" LIKE '%error%'
   OR "attribute.gen_ai.response.finish_reasons" LIKE '%aborted%'
GROUP BY model
```

### 2.6 TTFT

```sql
attribute.gen_ai.span.kind:"chat" | SELECT "attribute.gen_ai.request.model" AS model,
  AVG(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double))) AS avg_ttft_ms,
  APPROX_PERCENTILE(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)), 0.9) AS p90_ttft_ms
WHERE try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)) > 0
GROUP BY model
```

### 2.7 Tool calls

```sql
-- tool call count and failure rate
* | SELECT "attribute.gen_ai.tool.name" AS tool, COUNT(*) AS calls,
  COUNT_IF(statusCode IN ('ERROR','2')) AS errors
WHERE "attribute.gen_ai.span.kind" = 'tool'
GROUP BY tool
ORDER BY calls DESC LIMIT 20
```

### 2.8 ReAct rounds (loop detection)

```sql
* | SELECT traceID, MAX(try(CAST("attribute.gen_ai.react.round" AS bigint))) AS rounds
WHERE "attribute.gen_ai.react.round" IS NOT NULL
GROUP BY traceID
HAVING rounds > 10
ORDER BY rounds DESC LIMIT 50
```

## 3. Field dialect

| Semantic | AgentObs channel | Langfuse channel |
|---|---|---|
| Session | `attribute.gen_ai.session.id` | `attribute.langfuse.session.id` (fallback `session.id`) |
| User | `attribute.gen_ai.user.id` | `attribute.langfuse.user.id` / `user.id` |
| Model | `attribute.gen_ai.request.model` | `attribute.langfuse.observation.model.name` |
| Token | `attribute.gen_ai.usage.input_tokens` | `attribute.gen_ai.usage.input_tokens` or Langfuse usage |
| Type | `attribute.gen_ai.span.kind` | `attribute.langfuse.observation.type` |

## 4. Known pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| JSON sub-field `IN` subquery | Same SQL randomly returns 0 or N rows | Add `CAST(... AS varchar)` on both sides and on subquery `GROUP BY/ORDER BY` |
| `json_extract_scalar` returns null | Raw JSON read fails after JSON sub-field index is enabled | Use double-quote dot syntax `"attribute.gen_ai.request.model"` |
| Token count is 0 | Only `json_extract` and `total_tokens` fill rate is low | Use double-quote dot + `input+output` fallback |
| Inconsistent status | Some write `ERROR`, legacy `2`, success `UNSET` | Uniformly `statusCode IN ('ERROR','2')` |
| TTFT search reports not indexed | Field has no index by default | Use SQL `LIKE` or pull raw logs |
