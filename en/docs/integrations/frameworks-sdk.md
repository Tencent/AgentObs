# Framework SDK integration

> Overview of framework SDK integration, covering AgentScope (Python/Java), OpenAI Agents SDK, LangChain/LangGraph, Spring AI, and Eino. For Python scenarios, prefer the non-invasive agent; other frameworks use the corresponding SDK as needed.

## Key takeaways

1. Framework SDKs uniformly write the `entry → agent → step → chat / tool` Trace structure.
2. Authentication only supports SecretId/SecretKey (no anonymous upload); the Java SDK fails application startup when credentials are missing.
3. Region/private-network variables: most SDKs use `CLS_ENDPOINT`; Eino uses `CLS_DEFAULT_REGION` + `TENCENTCLOUD_SECRET_ID/KEY`.
4. Short-lived processes must call `shutdown()` / `flush()` before exit.
5. If a Python app supports both the agent and an SDK, prefer the Python agent; see the standalone docs below for full integration, configuration, and troubleshooting.

## 1. Overview

| SDK | Framework | Version | Install | Credential vars | Region var |
|---|---|---|---|---|---|
| AgentScope Python | AgentScope v1/v2 | 0.1.6 | `pip install tencentcloud-agentobs-sdk-agentscope` | `CLS_API_KEY` or `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| AgentScope Java | AgentScope Java 2.x | 0.0.6 | Maven/Gradle | `CLS_API_KEY` or `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| OpenAI Agents SDK | OpenAI Agents SDK (Python) | 0.0.3 | `pip install tencentcloud-agentobs-sdk-openai-agent` | `CLS_API_KEY` or `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| LangChain / LangGraph | LangChain, LangGraph, Deep Agents | 0.0.4 | `pip install tencentcloud-agentobs-sdk-langchain` | `CLS_API_KEY` or `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| Spring AI | Spring AI 1.0.x/2.0.x | 1.0.2 | Maven/Gradle | `CLS_API_KEY` or `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| Eino | CloudWeGo Eino v0.9.x (Go) | v0.1.1 | `go get` + Handler | `CLS_API_KEY` or `TENCENTCLOUD_SECRET_ID/KEY` | `CLS_DEFAULT_REGION` |

When `CLS_API_KEY` is set, every SDK ignores SecretId/SecretKey.

## 2. LangChain / LangGraph

Full config, content capture, and troubleshooting: [`langchain-sdk.md`](langchain-sdk.md).

```bash
pip install tencentcloud-agentobs-sdk-langchain
```

```python
import os
os.environ["CLS_API_KEY"] = "<ApiKey>"  # recommended; or CLS_SECRET_ID / CLS_SECRET_KEY
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

from tencentcloud_agentobs_sdk_langchain import setup
setup()

# continue using LangChain / LangGraph
```

- Content capture: `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` values `full` / `truncate` / `off`.
- Call the SDK's `shutdown()` before exit.

## 3. OpenAI Agents SDK

Full config and sub-agent troubleshooting: [`openai-agents-sdk.md`](openai-agents-sdk.md).

```bash
pip install tencentcloud-agentobs-sdk-openai-agent
```

```python
import os
os.environ["CLS_API_KEY"] = "<ApiKey>"  # recommended; or CLS_SECRET_ID / CLS_SECRET_KEY
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

from tencentcloud_agentobs_sdk_openai_agent import setup
setup()
```

> Do not call `set_tracing_disabled(True)`, or the trace processor the Spans depend on is disabled, producing 0 spans.

## 4. AgentScope

Full config for both Python/Java SDKs: [`agentscope-sdk.md`](agentscope-sdk.md).

### 4.1 Python

```bash
pip install tencentcloud-agentobs-sdk-agentscope
```

```python
import os
os.environ["CLS_API_KEY"] = "<ApiKey>"  # recommended; or CLS_SECRET_ID / CLS_SECRET_KEY
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

import agentscope
from tencentcloud_agentobs_sdk_agentscope import init
init()
```

> AgentScope 1.x needs `tqdm` installed and `mcp<2` recommended.

### 4.2 Java

After adding the Maven/Gradle dependency, during app initialization:

```java
ClsObservability.install();
```

Then register the corresponding middleware. The Java SDK throws `IllegalStateException` from `install()` when SecretId/SecretKey is missing, so the app cannot start.

## 5. Spring AI

Full registration, sampling, and streaming: [`spring-ai-sdk.md`](spring-ai-sdk.md).

After adding the Maven/Gradle dependency, register the `ObservationRegistry`:

```java
// register the ObservationHandler on the ObservationRegistry
```

JDK 17+ required. On Spring AI model-call 404, check whether the base URL has an extra `/v1` (the framework appends `/v1/chat/completions` itself).

## 6. Eino (Go)

```bash
go get github.com/TencentCloud/tencentcloud-agentobs-sdk-eino-go
```

```go
import (
    "os"
    // eino handler
)

os.Setenv("CLS_DEFAULT_REGION", "ap-guangzhou")
os.Setenv("CLS_TOPIC_ID", "<TopicId>")
os.Setenv("TENCENTCLOUD_SECRET_ID", "<SecretId>")
os.Setenv("TENCENTCLOUD_SECRET_KEY", "<SecretKey>")
```

Register the Handler, then use it. For private-network access, set `Intranet: true` in the `Config`; TTFT requires `EnableStreaming: true`.

See [`eino-sdk.md`](eino-sdk.md) for full ADK / Graph / Chain / Workflow registration, session association, sampling, and FAQ.

## 7. Verification

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

## 8. FAQ

| Symptom | Cause | Fix |
|---|---|---|
| 0 span reported (OpenAI Agents) | Tracing disabled | Do not call `set_tracing_disabled(True)` |
| Java app startup failure | Missing credentials | Configure SecretId/SecretKey |
| Eino returns region/credentials required | Wrong variable names | Use `CLS_DEFAULT_REGION`, `TENCENTCLOUD_SECRET_ID/KEY` |
| Spring AI model call 404 | base URL has `/v1` | Remove `/v1` |
| Last batch lost at script end | Not flushed | Call `shutdown()`/`flush()` before exit |
