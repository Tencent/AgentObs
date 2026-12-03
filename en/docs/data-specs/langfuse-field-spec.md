# Langfuse SDK Trace field spec

> Defines the Trace fields reported via Langfuse SDK + OpenTelemetry, for search/analysis, custom dashboards, and troubleshooting of Langfuse-type applications. For Agent-type applications, see `trace-span-spec.md`.

## Key takeaways

1. Langfuse-type applications keep native Langfuse semantics and are not normalized.
2. Each log record corresponds to one OTel Span; top-level fields are at the root, service environment in `resource`, business semantics in `attribute`.
3. `attribute` and `resource` are JSON-encoded strings in raw records; searches must use the `attribute.` / `resource.` prefix.
4. For session and user, prefer `attribute.session.id` / `attribute.user.id`; `attribute.langfuse.*` are mapped fields for legacy-name compatibility.
5. `attribute.user.id` is text type; even purely numeric user IDs must be searched as text.

## Data model

```json
{
  "traceID": "<32-char hex Trace ID>",
  "spanID": "<16-char hex Span ID>",
  "parentSpanID": "<parent Span ID>",
  "name": "<Span name>",
  "kind": "CLIENT",
  "start": "<Unix nanosecond timestamp>",
  "end": "<Unix nanosecond timestamp>",
  "duration": "<nanoseconds>",
  "statusCode": "OK",
  "resource": {
    "service.name": "<service name>",
    "telemetry.sdk.language": "python"
  },
  "attribute": {
    "langfuse.trace.name": "<Trace name>",
    "langfuse.environment": "production",
    "session.id": "<session ID>",
    "user.id": "<user ID>",
    "langfuse.observation.type": "generation",
    "langfuse.observation.model.name": "<model name>",
    "langfuse.observation.usage_details": {
      "input": 1000,
      "output": 200,
      "total": 1200
    }
  }
}
```

## Top-level Trace fields

The following fields are standard OpenTelemetry Span structure at the log root.

| Field | Type | Description |
|---|---|---|
| traceID | text | Unique Trace identifier, linking multiple Spans of the same request chain |
| spanID | text | Unique identifier of the current Span |
| parentSpanID | text | Parent Span identifier; usually empty for root Spans |
| name | text | Span name, usually equal to the operation name |
| kind | text | INTERNAL / CLIENT / SERVER / PRODUCER / CONSUMER |
| start / end | long | Start/end time in nanoseconds |
| duration | long | Duration in nanoseconds, usually end - start |
| statusCode | text | OK / ERROR / UNSET |
| statusMessage | text | Status message on failure |
| links / logs | text | Span links / Span Events |
| host | text | Reporting host |
| service | text | Reporting service name |
| otlp.name / otlp.version | text | Exporter or SDK name / version |

## Resource fields

Resource is injected automatically by the OpenTelemetry SDK; searches must use the `resource.` prefix.

| Field | Type | Description |
|---|---|---|
| resource.service.name | text | Service name |
| resource.service.version | text | Service version |
| resource.deployment.environment | text | Deployment environment, e.g. dev / test / prod |
| resource.host.arch / host.id | text | Host architecture / host identifier |
| resource.telemetry.sdk.language | text | SDK language, e.g. python / nodejs |
| resource.telemetry.sdk.name / version | text | SDK name / version |
| resource.process.pid | long | Process PID |
| resource.process.command / command_args | text | Process launch command / arguments |
| resource.process.executable.name / path | text | Executable name / path |
| resource.process.owner | text | Owning user of the process |
| resource.process.runtime.name / version / description | text | Runtime name / version / description |

## Trace-level fields

Session-level information recorded on the root Span; searches must use the `attribute.` prefix.

| Field | Type | Description |
|---|---|---|
| attribute.langfuse.trace.name | text | Trace name |
| attribute.langfuse.trace.input / output | text | Root Span input / final result |
| attribute.langfuse.trace.tags | text | Tag array |
| attribute.langfuse.trace.public | text | Public flag |
| attribute.langfuse.trace.metadata | json | Trace metadata; can pass through business custom key-values |
| attribute.langfuse.environment | text | Langfuse environment, matching OTel deployment.environment |
| attribute.langfuse.release | text | App version or release identifier |
| attribute.langfuse.version | text | Langfuse SDK version |
| attribute.langfuse.internal.is_app_root / as_root | text | Root Span marker |

Fallback field names (read when the primary field is absent):

| Field | Description |
|---|---|
| attribute.langfuse.public | Fallback for `langfuse.trace.public` |
| attribute.langfuse.tags | Fallback for `langfuse.trace.tags` |
| attribute.langfuse.metadata | Common fallback for `langfuse.trace.metadata` / `langfuse.observation.metadata` |

## Session and user fields

| Field | Type | Description |
|---|---|---|
| attribute.session.id | text | Session ID, recommended field |
| attribute.user.id | text | User ID, recommended field |
| attribute.langfuse.session.id | text | Session ID mapping for legacy naming |
| attribute.langfuse.user.id | text | User ID mapping for legacy naming |

`attribute.user.id` is text type; do not search by numeric type even if the value is numeric, or non-numeric user IDs will fail to match.

## Observation-level fields

An Observation corresponds to a child Span, of type generation, span, or event.

| Field | Type | Description |
|---|---|---|
| attribute.langfuse.observation.type | text | generation / span / event |
| attribute.langfuse.observation.input | json | Input, can contain message list and tool descriptions |
| attribute.langfuse.observation.output | text | Model output or operation result |
| attribute.langfuse.observation.level | text | DEBUG / DEFAULT / WARNING / ERROR |
| attribute.langfuse.observation.status_message | text | Status message, aligned with top-level statusMessage |
| attribute.langfuse.observation.model.name | text | Model name; required for generation type |
| attribute.langfuse.observation.model.parameters | text | temperature, top_p, max_tokens, etc. |
| attribute.langfuse.observation.usage_details | json | Token usage object |
| attribute.langfuse.observation.usage_details.input / output / total | long | Input / output / total tokens |
| attribute.langfuse.observation.cost_details | text | Cost details, broken down by input / output / total |
| attribute.langfuse.observation.completion_start_time | text | First-token return time, used to compute TTFT |
| attribute.langfuse.observation.metadata | json | Observation metadata; can pass through business custom key-values |

## LLM message fields

Sub-fields of `attribute.langfuse.observation.input`:

| Field | Type | Description |
|---|---|---|
| attribute.langfuse.observation.input.messages | text | LLM message array, OpenAI messages format |
| attribute.langfuse.observation.input.tools | text | Available tool descriptions |
| attribute.langfuse.observation.input.toolCalls | text | Tool call results |

## metadata integration conventions

The following are fixed keys written into metadata by integrations such as OpenAI, LangChain, and Vercel AI SDK. When session and user fields are absent, fallback values can be extracted from these:

| Field | Purpose |
|---|---|
| attribute.langfuse.trace.metadata.langfuse_user_id | User ID fallback |
| attribute.langfuse.trace.metadata.langfuse_session_id | Session ID fallback |
| attribute.langfuse.trace.metadata.langfuse_tags | Tag fallback |
| attribute.langfuse.observation.metadata.langfuse_user_id | Observation-level user ID fallback |
| attribute.langfuse.observation.metadata.langfuse_session_id | Observation-level session ID fallback |
| attribute.langfuse.observation.metadata.langfuse_tags | Observation-level tag fallback |

## Business custom fields

Pass business custom key-values through the Langfuse SDK's `metadata` parameter; they land in `attribute.langfuse.trace.metadata` or `attribute.langfuse.observation.metadata` and are searched by full path.

Custom fields must not override standard fields and must not report passwords, keys, tokens, or personal information.

## Not currently supported

The following fields currently do not participate in indexing and SQL analysis, only full-text search:

- `attribute.langfuse.observation.prompt.name`: corresponding to Langfuse Prompt management.
- `attribute.langfuse.experiment.*`: corresponding to Langfuse Evaluation and Experiment.

## Search examples

Find ERROR-level Observations:

```
"attribute.langfuse.observation.level":"ERROR"
```

Token usage by model:

```sql
* | SELECT "attribute.langfuse.observation.model.name" AS model,
         SUM("attribute.langfuse.observation.usage_details.total") AS total_tokens,
         SUM("attribute.langfuse.observation.usage_details.input") AS input_tokens,
         SUM("attribute.langfuse.observation.usage_details.output") AS output_tokens,
         COUNT(*) AS calls
  GROUP BY model
  ORDER BY total_tokens DESC
  LIMIT 10
```

Call count by user:

```sql
* | SELECT "attribute.user.id" AS uid, COUNT(*) AS cnt
  GROUP BY uid
  ORDER BY cnt DESC
```

Full call chain of a single Trace:

```sql
traceID:"<Trace ID>"
  | SELECT spanID, parentSpanID, name,
           "attribute.langfuse.observation.type" AS obs_type,
           duration
    ORDER BY start ASC
```
