# Quick start

> Explains how to choose an integration method for your scenario and gives the minimal integration steps for each. Intended for developers integrating with AgentObs for the first time.

## Key takeaways

1. Integration methods fall into five groups by target: local coding agents use **onesuite-pilot**; DeepSeek Harness uses the **DSH plugin**; Python frameworks and model SDKs prefer the **Python agent**, others use **framework SDKs**; apps already instrumented with Langfuse use **Langfuse SDK + OTLP direct export**; cloud products use **cloud-product-side delivery**.
2. All integrations require creating an "Application" first to obtain the Trace log topic; the minimum reporting permission is `cls:pushLog` on the target topic. Prefer an **API Key** (`CLS_API_KEY`): onesuite-pilot, the Python agent, all six framework SDKs, DSH, Pi and Langfuse support it, and it outranks SecretId/SecretKey.
3. Integration is complete not when "installation succeeds", but when **a structurally complete Trace appears in the console**.
4. Short-lived processes must call `shutdown()` / `flush()` before exit, or the final batch is lost.

Before integrating, you can visit the [AgentObs demo environment](https://clsdemo.qcloud.com/cls/agent/observe) to preview dashboards, traces, and sessions (demo data; writes and configuration changes are not supported).

## 1. How to choose

Check in order; stop at the first match:

1. Observing local coding agents such as CodeBuddy, WorkBuddy, Claude Code, Codex, Cursor, OpenCode → onesuite-pilot.
2. DeepSeek Harness (DSH) → DSH plugin (do not also let onesuite-pilot collect DSH, or duplicates arise).
3. Self-built Python app using OpenAI SDK, OpenAI Agents SDK, Anthropic SDK, LangChain/LangGraph, AgentScope, LiteLLM, Google ADK, Claude Agent SDK, or MCP → prefer the Python agent (non-invasive).
4. Self-built Java / Go app using AgentScope, Spring AI, Eino, or trpc-agent-go → the corresponding framework SDK.
5. Existing Langfuse instrumentation, or other frameworks / self-built apps → Langfuse SDK via OTLP export.
6. Data from AI gateway, ClawPro, model routing CMR, or TokenHub → enable delivery or observability on the cloud product side.

### Master comparison table

| Method | Target | Install | Credentials | Anonymous | STS | Region/private variable |
|---|---|---|---|---|---|---|
| onesuite-pilot | Local coding agents | `installer.sh` / `installer.ps1` (v1.2.12) | API Key or SecretId/SecretKey | ✅ `--cls-uin` | ❌ | `--cls-endpoint` |
| onesuite-pilot (container) | Coding agents in TKE | console-generated container config | API Key or SecretId/SecretKey | ✅ `--cls-uin` | ❌ | `--cls-endpoint` |
| DSH plugin | DeepSeek Harness CLI | `dsh plugin add tencentcloud-agentobs-sdk-dsh` (0.1.1) | API Key or SecretId/SecretKey | ✅ `CLS_UIN` | ❌ | `CLS_ENDPOINT` |
| Python agent | Python frameworks & model SDKs | `pip install tencentcloud-agentobs-python-agent` | API Key or SecretId/SecretKey | ❌ | ❌ | `CLS_REGION` / `CLS_NETWORK` |
| AgentScope Python | AgentScope v1/v2 | `pip install tencentcloud-agentobs-sdk-agentscope` (0.1.6) | API Key or SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| AgentScope Java | AgentScope Java 2.x | Maven/Gradle (0.0.6) | API Key or SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| OpenAI Agents SDK | OpenAI Agents SDK (Python) | `pip install tencentcloud-agentobs-sdk-openai-agent` (0.0.3) | API Key or SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| LangChain / LangGraph | LangChain, LangGraph | `pip install tencentcloud-agentobs-sdk-langchain` (0.0.4) | API Key or SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| Spring AI | Spring AI 1.0.x/2.0.x | Maven/Gradle (1.0.2) | API Key or SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| Eino | CloudWeGo Eino v0.9.x (Go) | `go get` + Handler (v0.1.1) | API Key or SecretId/SecretKey | ❌ | ❌ | `CLS_DEFAULT_REGION` |
| Pi SDK | Pi Coding Agent plugin (Node.js) | `npm install tencentcloud-agentobs-sdk-pi` (0.1.1) | API Key or SecretId/SecretKey | ✅ `CLS_UIN` | ❌ | `CLS_ENDPOINT` |
| trpc-agent-go | trpc-agent-go (Go) | `go get` + Exporter | SecretId/SecretKey (`TENCENTCLOUD_SECRET_ID/KEY`) | ❌ | ❌ | `CLS_REGION` |
| Langfuse SDK | Apps instrumented with Langfuse | OTel OTLP/HTTP exporter | API Key, SecretId/SecretKey or STS | ❌ | ✅ | `CLS_DEFAULT_REGION` in URL |
| Cloud product delivery | AI gateway / ClawPro / model routing CMR / TokenHub | enable in cloud console | cloud-side authorization | — | — | cloud console config |

### Scenario → method

Find the integration target in the table, then choose the method. If a framework supports both the Python agent (non-invasive) and an SDK, prefer the Python agent.

| Scenario | Target | Method and doc |
|---|---|---|
| AI Agent | CodeBuddy, WorkBuddy, Claude Code, Codex, Cursor, OpenCode, MiMo Code, OpenClaw, Pi Coding Agent, Hermes Agent, etc. | Host or container: `../integrations/onesuite-pilot.md` |
| AI Agent | DeepSeek Harness | DSH plugin `../integrations/deepseek-harness.md`; or onesuite-pilot `../integrations/onesuite-pilot.md` |
| Python | OpenAI Agents SDK, LangChain/LangGraph, AgentScope, Google ADK, Claude Agent SDK; OpenAI SDK, Anthropic SDK, LiteLLM; MCP | Prefer Python agent `../integrations/python-agent.md`; SDKs in `../integrations/frameworks-sdk.md` |
| Java | Spring AI, AgentScope | Framework SDK `../integrations/frameworks-sdk.md` |
| Go | Eino, trpc-agent-go | `../integrations/eino-sdk.md` / `../integrations/trpc-agent-go.md` |
| Other | Other frameworks, self-built apps, or existing Langfuse instrumentation | Langfuse SDK `../integrations/langfuse-sdk.md` |
| Cloud product | AI gateway, ClawPro, model routing CMR, TokenHub | `../integrations/cloud-gateways.md` |

### Integration comparison

| Capability / environment | onesuite-pilot | Python agent | SDK & plugins | Langfuse SDK |
|---|---|---|---|---|
| Operation | Run one install command, no app-code changes | Install agent and configure env vars, no business-code changes | Add dependency and initialization code | Reuse Langfuse instrumentation, point exporter at AgentObs |
| Environments | macOS, Linux, Windows hosts; TKE containers | Linux, macOS | Depends on app runtime | Depends on app runtime |
| Skill auto-onboarding | Yes (host) | Yes | Yes | Yes |
| Upgrade impact | Host auto-upgrades as configured; containers need restart or image rebuild | Update agent then restart app | Update dependency then restart app | Update dependency then restart app |

## 2. Prerequisite: create an application and collect three values

Every integration needs these three values; prepare them before continuing:

| Value | Example | Where to get it |
|---|---|---|
| Region | `ap-guangzhou` | The region chosen when creating the application; the endpoint is `<region>.cls.tencentcs.com` (`<region>.cls.tencentyun.com` on the cloud private network) |
| Trace topic ID | `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` | The application's "Quick onboarding" page; or find the topic named `{application name}-trace-topic` in the log topic list and copy its ID. **Use the topic ID, not the application ID (`agent-app-...`)** |
| API Key | `cls_ik_...` | Create one for the application with `CreateApiKey`, see [`docs/api/api-key.md`](../api/api-key.md); or use SecretId/SecretKey from [API key management](https://console.cloud.tencent.com/cam/capi) |

Steps:

1. Open the [Agent Observability console](https://console.cloud.tencent.com/cls/agent/observe) (Tencent Cloud console → Application Center → "Agent Observability").
2. Create an application: name, region, logset. The system automatically creates the Trace log topic and initializes indexes.
3. Copy the Trace topic ID from the application's "Quick onboarding" page, and read the instructions for your integration method.
4. Create an API Key: call `CreateApiKey` in [API Explorer](https://console.cloud.tencent.com/api/explorer?Product=cls&Version=2020-10-16&Action=CreateApiKey) with `ApplicationId` set to the application ID. The full key is shown only once; save it immediately.

Or collect all three values with one script (find or create the application → get the Trace topic → create an API Key, printing ready-to-`export` variables):

```bash
cd examples/python/agent-application && pip install -r requirements.txt
export TENCENTCLOUD_SECRET_ID=<SecretId> TENCENTCLOUD_SECRET_KEY=<SecretKey> TENCENTCLOUD_REGION=ap-guangzhou
AGENTOBS_APPLICATION_NAME=my-agent-app python get_credentials.py > agentobs.env && source agentobs.env
```

Variable names differ across integrations (`CLS_REGION` / `CLS_ENDPOINT` / `CLS_DEFAULT_REGION`, `CLS_TRACE_TOPIC_ID` / `CLS_TOPIC_ID`); see the table in section 9.

## 3. onesuite-pilot (local coding agents)

1. In the console, select the agent tool and generate the install command.
2. Run `installer.sh` (macOS/Linux) or `installer.ps1` (Windows), passing credentials via environment variables or arguments.
3. **Fully restart the IDE / CLI** (Claude Code needs a new terminal), start a new session and send two messages.
4. After about 1 minute, run `onesuite-pilot status` and confirm "reporting normal"; on failure, run `onesuite-pilot doctor`.

```bash
curl -fsSL https://onesuite-pilot-1254077820.cos.ap-shanghai.myqcloud.com/onesuite-pilot/installer.sh | bash -s -- install \
  --cls-endpoint '<region>.cls.tencentcs.com' \
  --cls-topic-id '<TopicId>' \
  --cls-api-key  '<ApiKey>'
```

On Windows use `-ClsApiKey`; alternatively use `--cls-secret-id` / `--cls-secret-key`, or `--cls-uin` for anonymous writes. When several credentials are passed, precedence is `API Key > SecretId/SecretKey > UIN`.

> `--agents` is optional: without it, every agent detected on the machine is enabled. To enable only some agents, pass comma-separated ids from `agents.d` (e.g. `--agents 'claude-code,codex'`). A wrong id does not error, but that agent is not enabled. Full id table: [`docs/integrations/onesuite-pilot.md`](../integrations/onesuite-pilot.md).

For container (TKE) environments, generate the container install config in the console and deploy to the cluster; upgrades require restarting the container or rebuilding the image. See [`docs/integrations/onesuite-pilot.md`](../integrations/onesuite-pilot.md).

## 4. Framework SDK (LangChain example)

```bash
pip install tencentcloud-agentobs-sdk-langchain
```

```python
import os
os.environ["CLS_API_KEY"] = "<ApiKey>"          # recommended; overrides SecretId/SecretKey
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

from tencentcloud_agentobs_sdk_langchain import setup
setup()
# continue using LangChain / LangGraph as usual
```

Without an API Key, use `CLS_SECRET_ID` / `CLS_SECRET_KEY` instead; when both are set, the API Key wins.

See [`docs/integrations/frameworks-sdk.md`](../integrations/frameworks-sdk.md).

Runnable ReAct example: [`examples/python/langchain`](../../../examples/python/langchain).

## 5. Python agent (non-invasive)

Python apps prefer the agent, with no business-code changes:

```bash
pip install tencentcloud-agentobs-python-agent
export CLS_REGION=ap-guangzhou
export CLS_API_KEY='<ApiKey>'
export CLS_TRACE_TOPIC_ID='<TopicId>'
agentobs-instrument python app.py
```

See [`docs/integrations/python-agent.md`](../integrations/python-agent.md).

Runnable LangGraph ReAct example: [`examples/python/python-agent`](../../../examples/python/python-agent).

## 6. Langfuse SDK (OTLP direct export)

1. Create an instrumentation file and import it **first** in the entry point.
2. Configure `.env`: `CLS_DEFAULT_REGION`, `CLS_TOPIC_ID`, and a credential — `CLS_API_KEY` is recommended; or `TENCENTCLOUD_SECRET_ID` / `TENCENTCLOUD_SECRET_KEY` (plus `TENCENTCLOUD_TOKEN` for STS). Precedence: API Key > long-term keys > STS.
3. Point the OTLP/HTTP exporter at `https://{region}.cls.tencentcs.com/v1/traces` with a `topic_id` header; use `x-cls-apikey: <ApiKey>` for API Key, or HTTP Basic for keys.
4. Call `langfuse.shutdown()` (Python) or `await sdk.shutdown()` (Node) before exit.

See [`docs/integrations/langfuse-sdk.md`](../integrations/langfuse-sdk.md).

Runnable direct-export example: [`examples/python/langfuse`](../../../examples/python/langfuse).

## 7. DeepSeek Harness plugin

DSH has two paths; choose one, never both, or the same task produces duplicate Traces:

1. **DSH plugin (recommended)**: install the plugin directly in the DSH CLI.
2. **onesuite-pilot**: if onesuite-pilot already collects local agents, let it also collect DSH; no separate plugin needed.

DSH plugin minimal integration:

```bash
dsh plugin --profile web add tencentcloud-agentobs-sdk-dsh
```

```bash
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_API_KEY='<ApiKey>'
```

Restart DSH after installation and confirm the log shows `[cls-dsh] loaded`. See [`docs/integrations/deepseek-harness.md`](../integrations/deepseek-harness.md).

## 8. Verify reporting

Check the latest Trace under "Traces" in the application, or run in Search & Analysis on the Trace topic:

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

Average latency by model:

```sql
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model, AVG(duration) / 1000000 AS avg_ms GROUP BY model
```

### 8.1 Validate structure locally (recommended)

If you have exported span JSON from the console or SearchLog, validate parent-child links and kind-specific attributes directly:

```bash
pip install jsonschema
python scripts/validate-trace.py trace-export.json
```

`PASS` means the Trace structure is complete; `ERROR` points to the exact `spanID` and field. See [`examples/traces/full-trace.json`](../../../examples/traces/full-trace.json) for a full chain.

## 9. API Key integration

An API Key is the recommended long-lived credential: it is bound to one application, created with `CreateApiKey` (see section 2 and [`docs/api/api-key.md`](../api/api-key.md)), and can be disabled or deleted on its own if leaked without affecting other resources. The methods below read `CLS_API_KEY` and prefer it over SecretId/SecretKey.

| Method | Current version | Auth variable | Topic / region variable |
|---|---|---|---|
| Python agent | `tencentcloud-agentobs-python-agent` 0.1.0b5 | `CLS_API_KEY` | `CLS_TRACE_TOPIC_ID` / `CLS_REGION` |
| LangChain / LangGraph | `tencentcloud-agentobs-sdk-langchain` 0.0.4 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| OpenAI Agents SDK | `tencentcloud-agentobs-sdk-openai-agent` 0.0.3 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| AgentScope Python | `tencentcloud-agentobs-sdk-agentscope` 0.1.6 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| AgentScope Java | `tencentcloud-agentobs-sdk-agentscope-java` 0.0.6 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| Spring AI | `tencentcloud-agentobs-sdk-springai-java` 1.0.2 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| Eino | `tencentcloud-agentobs-sdk-eino-go` v0.1.1 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_DEFAULT_REGION` |
| DSH plugin | `tencentcloud-agentobs-sdk-dsh` 0.1.1 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| Pi SDK | `tencentcloud-agentobs-sdk-pi` 0.1.1 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| onesuite-pilot | v1.2.12 | install arg `--cls-api-key` / `-ClsApiKey` | `--cls-topic-id` / `--cls-endpoint` |
| Langfuse SDK (OTLP direct) | OTel OTLP/HTTP exporter | `CLS_API_KEY` (header `x-cls-apikey`) | `CLS_TOPIC_ID` / `CLS_DEFAULT_REGION` |

> onesuite-pilot (v1.2.12) does not read the `CLS_API_KEY` environment variable; pass the key with the install argument `--cls-api-key` / `-ClsApiKey`, which is written to `flushers.cls.apiKey` in the config file (see section 3).

### 9.1 Python agent

```bash
export CLS_REGION=ap-guangzhou
export CLS_API_KEY='<ApiKey>'
export CLS_TRACE_TOPIC_ID='<TopicId>'
agentobs-instrument python app.py
```

### 9.2 Python framework SDKs

All three Python SDKs share the same variable names; swap the package and the setup import:

```python
import os
os.environ["CLS_API_KEY"] = "<ApiKey>"
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

# LangChain / LangGraph
from tencentcloud_agentobs_sdk_langchain import setup
# OpenAI Agents SDK
# from tencentcloud_agentobs_sdk_openai_agent import setup
# AgentScope
# from tencentcloud_agentobs_sdk_agentscope import setup

setup()
```

To pass values explicitly, build `CLSConfig(api_key="<ApiKey>", endpoint=..., topic_id=...)`.

### 9.3 Java SDKs

Both Spring AI and AgentScope Java read `CLS_API_KEY` from the environment; set it before the app starts:

```bash
export CLS_API_KEY='<ApiKey>'
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
```

When `CLS_API_KEY` is present, `CLS_SECRET_ID` / `CLS_SECRET_KEY` are ignored. Full dependency and initialization code: [`docs/integrations/spring-ai-sdk.md`](../integrations/spring-ai-sdk.md) and [`docs/integrations/agentscope-sdk.md`](../integrations/agentscope-sdk.md).

### 9.4 Go (Eino)

```bash
export CLS_API_KEY='<ApiKey>'
export CLS_DEFAULT_REGION='ap-guangzhou'
export CLS_TOPIC_ID='<TopicId>'
```

You can also set `agentobs.Config{APIKey: "..."}` explicitly; precedence is `Config.APIKey` > `Config.SecretID/SecretKey` > `CLS_API_KEY` > `TENCENTCLOUD_SECRET_ID/KEY`.

### 9.5 Node.js (DSH plugin / Pi SDK)

```bash
export CLS_API_KEY='<ApiKey>'
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
```

Pi can still use `CLS_UIN` anonymous upload (the topic must enable anonymous upload), but the API Key is recommended. Do not enable DSH and Pi at the same time, or Traces will be duplicated.

## 10. Credentials and permissions

All methods need only `cls:pushLog` to write to the log topic; use a CAM sub-account key authorized only on the target topic. See [`docs/getting-started/auth-and-access.md`](auth-and-access.md).

## 11. Cloud product integration

AI gateway, ClawPro, model routing CMR, and TokenHub enable delivery or observability in their own consoles, with no SDK or code changes:

- AI gateway: instance details → data observability → traces and sessions.
- ClawPro: admin console → operations observability / session management / tokens monitoring.
- Model routing CMR: instance details → observability.
- TokenHub: platform management → platform config → system config → log collection.

See [`docs/integrations/cloud-gateways.md`](../integrations/cloud-gateways.md).

## Notes

- With existing Langfuse instrumentation, point the OTLP exporter at AgentObs directly; no need to deploy a Langfuse Server, and do not send to Langfuse Cloud.
- Integrations can be combined: local agents and self-built apps can use the collector, Python agent, or SDK separately, with data merged into one application.
- Do not enable multiple reporting paths for one instance: onesuite-pilot + DSH plugin, or Python agent + SDK writing to the same topic, will duplicate Traces.
- Except for the Langfuse SDK, all reported Trace data follows the same semantic spec.
