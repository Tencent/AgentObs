# Langfuse SDK integration (OTLP direct export)

> Explains how to keep existing Langfuse instrumentation and switch to an OpenTelemetry OTLP/HTTP exporter that writes traces to the log topic. For apps already instrumented with Langfuse, and for frameworks or self-built apps not yet covered (fallback path).

## Key takeaways

1. The approach is "Langfuse SDK + OTel OTLP/HTTP exporter", writing to `https://{region}.cls.tencentcs.com/v1/traces`, with existing instrumentation unchanged.
2. Authentication supports SecretId/SecretKey (Basic `<SecretId>:<SecretKey>`) and STS temporary credentials (`<TmpSecretId>#<Token>:<TmpSecretKey>`); anonymous upload is not supported.
3. The instrumentation file must be imported **first** in the entry point, or the global Provider is already taken and no Spans are received.
4. Short-lived scripts must call `shutdown()` before exit, or the final batch is lost.

## 1. Step overview

1. Configure `.env` (credentials, region, service name).
2. Install dependencies (Langfuse + OpenTelemetry).
3. Create the instrumentation file.
4. Import instrumentation first in the entry point.
5. Verify reporting.

## 2. Python

### 2.1 Install dependencies

```bash
pip install langfuse==3.15.0 opentelemetry-sdk==1.45.2 opentelemetry-exporter-otlp-proto-http==1.45.2
```

### 2.2 Environment variables

```dotenv
TENCENTCLOUD_SECRET_ID=<SecretId>
TENCENTCLOUD_SECRET_KEY=<SecretKey>
CLS_DEFAULT_REGION=ap-guangzhou
CLS_TOPIC_ID=<TopicId>
SERVICE_NAME=my-llm-app
```

### 2.3 instrumentation file

```python
# instrumentation.py
import os
import base64
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from langfuse import Langfuse

region = os.environ["CLS_DEFAULT_REGION"]
endpoint = f"https://{region}.cls.tencentcs.com/v1/traces"

auth = base64.b64encode(
    f'{os.environ["TENCENTCLOUD_SECRET_ID"]}:{os.environ["TENCENTCLOUD_SECRET_KEY"]}'.encode()
).decode()

resource = Resource.create({"service.name": os.environ.get("SERVICE_NAME", "my-llm-app")})
provider = TracerProvider(resource=resource)
exporter = OTLPSpanExporter(
    endpoint=endpoint,
    headers={"Authorization": f"Basic {auth}", "topic_id": os.environ["CLS_TOPIC_ID"]},
)
provider.add_span_processor(BatchSpanProcessor(exporter))

# explicitly bind provider and exporter to Langfuse, so its own exporter
# does not send to Langfuse Cloud
langfuse = Langfuse(tracer_provider=provider)
```

First line in the entry point:

```python
import instrumentation  # noqa: F401
```

Before exit:

```python
langfuse.shutdown()
```

## 3. TypeScript / Node.js

Install dependencies (`@langfuse/*@6.1.1`, `@opentelemetry/sdk-node@0.223.2`, etc.), use the OTLP/HTTP exporter pointing to `https://{region}.cls.tencentcs.com/v1/traces`, and `await sdk.shutdown()` before exit.

## 4. Field mapping

Top-level fields come from OTel Spans; Langfuse business attributes are inside `attribute`:

| Semantic | Common attributes |
|---|---|
| User | `langfuse.user.id`, `user.id`, `userId` |
| Session | `langfuse.session.id`, `session.id`, `sessionId` |
| Model | `langfuse.observation.model.name`, `gen_ai.request.model` |
| Input/output | `langfuse.observation.input` / `output` |
| Token | `gen_ai.usage.input_tokens` / `output_tokens` |
| Type/level | `langfuse.observation.type`, `langfuse.observation.level` |

Sample the actual attribute names before analysis; do not treat these as top-level fields.

## 5. Verification

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

## 6. FAQ

Runnable example: [`examples/python/langfuse`](../../../examples/python/langfuse).

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | `Failed to export span batch code: 401` | Langfuse's own exporter uses a placeholder key to Langfuse Cloud | Bind explicitly with `Langfuse(tracer_provider=..., span_exporter=...)` |
| 2 | No Spans at all | instrumentation imported after `langfuse` | Put it first in the entry point |
| 3 | Final batch lost at script end | Not flushed | `langfuse.shutdown()` / `await sdk.shutdown()` |
| 4 | TypeScript exports only some Spans | `LangfuseSpanProcessor` filters by default | Pass `shouldExportSpan: () => true` |
| 5 | TypeScript data long delayed | `flushInterval` is in seconds | Write `5`, not `5000` |
| 6 | STS reporting fails after a while | Temporary credentials expired | Refresh periodically and restart the app |
| 7 | User/session dimensions empty | Attributes not passed | Pass via `propagate_attributes` |

## 7. Permissions and sampling

Writing the target topic requires `cls:pushLog`. In production, configure sampling (e.g. `ParentBased(TraceIdRatioBased(0.1))`) to control write volume.
