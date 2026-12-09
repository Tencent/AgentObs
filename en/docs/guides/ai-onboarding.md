# AI onboarding workflow

> For AI coding assistants that are helping a user connect an application to Agent Observability. Follow six steps: identify the scenario → pick the integration method → collect three values → write configuration → run → verify. Each step states what to ask the user, which doc to read, and what counts as done.

## Key points

1. If your client supports Skills, have the user install the [Agent Observability Skill](../integrations/agentobs-skill.md) (`https://skillhub.cn/skills/tencentcloud-agentobs-skill`); it onboards and verifies automatically. Otherwise follow this page.
2. Onboarding needs only three values: **region**, **Trace topic ID**, and a **credential** (API Key recommended). If any is missing, nothing is reported — and the app still starts without an error.
3. **Never ask the user to paste keys into the chat.** Have the user put them in environment variables or a `.env` file, or run `get_credentials.py` in their own terminal.
4. Variable names differ by integration method; **do not copy variable names across methods** (for example, the Python agent uses `CLS_TRACE_TOPIC_ID`, SDKs use `CLS_TOPIC_ID`).
5. A successful install is not a finished onboarding. It is done only when a Trace from this run shows up in the console or in search.

## Step 1: Identify the scenario

Read the project before asking the user. Check in order:

| Check | How to tell |
|---|---|
| Is the target a local coding agent? | The user means a tool such as CodeBuddy, WorkBuddy, Claude Code, Codex, Cursor, or OpenCode, not their own code |
| Language | `requirements.txt` / `pyproject.toml` → Python; `pom.xml` / `build.gradle` → Java; `go.mod` → Go; `package.json` → Node.js |
| Framework | Dependencies include `openai`, `openai-agents`, `langchain` / `langgraph`, `agentscope`, `litellm`, `google-adk`, `anthropic`, `claude-agent-sdk`, `spring-ai`, `cloudwego/eino`, `trpc-agent-go`, or `langfuse` |
| Runtime | OS (the Python agent does not support Windows), Python version (the agent needs 3.10+), container or not |
| Existing integration | Code already calls a `tencentcloud_agentobs_*` `setup()`, the start command already has `agentobs-instrument`, or `onesuite-pilot` is installed |

If you cannot tell, ask one question only: "Which program do you want to observe, and what language and framework is it written in?"

## Step 2: Pick the integration method

Stop at the first match:

| Scenario | Method | Doc | Example to follow |
|---|---|---|---|
| Local coding agent | onesuite-pilot | [`onesuite-pilot.md`](../integrations/onesuite-pilot.md) | [`examples/agent-tools`](../../../examples/agent-tools) |
| DeepSeek Harness | DSH plugin | [`deepseek-harness.md`](../integrations/deepseek-harness.md) | — |
| Python + a framework or model SDK supported by the agent, Linux/macOS, Python 3.10+ | Python agent | [`python-agent.md`](../integrations/python-agent.md) | [`python/python-agent`](../../../examples/python/python-agent), [`python/openai-sdk`](../../../examples/python/openai-sdk) |
| Python, but the agent cannot be used (e.g. Windows, Python 3.9) | Framework SDK | [`frameworks-sdk.md`](../integrations/frameworks-sdk.md) | [`python/langchain`](../../../examples/python/langchain), [`python/openai-agents`](../../../examples/python/openai-agents) |
| Java (Spring AI / AgentScope) | Framework SDK | [`spring-ai-sdk.md`](../integrations/spring-ai-sdk.md), [`agentscope-sdk.md`](../integrations/agentscope-sdk.md) | [`java/spring-ai`](../../../examples/java/spring-ai) |
| Go (Eino) | Eino SDK | [`eino-sdk.md`](../integrations/eino-sdk.md) | [`go/eino`](../../../examples/go/eino) |
| Go (trpc-agent-go) | OTLP direct export | [`trpc-agent-go.md`](../integrations/trpc-agent-go.md) | [`go/trpc-agent-go`](../../../examples/go/trpc-agent-go) |
| Existing Langfuse instrumentation, or other frameworks | Langfuse SDK + OTLP | [`langfuse-sdk.md`](../integrations/langfuse-sdk.md) | [`python/langfuse`](../../../examples/python/langfuse) |

Use one method per process. Enabling both the Python agent and a framework SDK, or both onesuite-pilot and the DSH plugin, produces duplicate Traces.

## Step 3: Collect three values

| Value | How to ask | Where the user gets it |
|---|---|---|
| Region | "Which region is the application in? For example `ap-guangzhou`." | The region chosen when creating the application in the [console](https://console.cloud.tencent.com/cls/agent/observe) |
| Trace topic ID | "Please put the Trace topic ID from the application's Quick onboarding page into the config." | The application's "Quick onboarding" page, or the topic named `{application name}-trace-topic` in the log topic list. It is a UUID, **not the application ID starting with `agent-app-`** |
| API Key | "Please create an API Key and set it as `CLS_API_KEY`; don't send it to me." | Call `CreateApiKey` in [API Explorer](https://console.cloud.tencent.com/api/explorer?Product=cls&Version=2020-10-16&Action=CreateApiKey) with `ApplicationId` set to the application ID; see [`api-key.md`](../api/api-key.md) |

If the user has no application yet, have them create one in the console first. If the user has cloud API keys, they can run a script in their own terminal to get all three values at once:

```bash
cd examples/python/agent-application && pip install -r requirements.txt
export TENCENTCLOUD_SECRET_ID=<SecretId> TENCENTCLOUD_SECRET_KEY=<SecretKey> TENCENTCLOUD_REGION=ap-guangzhou
AGENTOBS_APPLICATION_NAME=my-agent-app python get_credentials.py > agentobs.env && source agentobs.env
```

Without an API Key, SecretId/SecretKey ([API key management](https://console.cloud.tencent.com/cam/capi)) also works; it needs `cls:pushLog` on the target topic, see [`auth-and-access.md`](../getting-started/auth-and-access.md).

## Step 4: Write configuration

Use the variable names of the chosen method:

| Method | Region / endpoint | Topic | Credential | Other |
|---|---|---|---|---|
| Python agent | `CLS_REGION=ap-guangzhou` | `CLS_TRACE_TOPIC_ID` | `CLS_API_KEY` | `OTEL_SERVICE_NAME` (recommended, for filtering) |
| Python / Java framework SDKs, DSH, Pi | `CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com` | `CLS_TOPIC_ID` | `CLS_API_KEY` | — |
| Eino | `CLS_DEFAULT_REGION=ap-guangzhou` | `CLS_TOPIC_ID` | `CLS_API_KEY` | — |
| Langfuse + OTLP | `CLS_DEFAULT_REGION=ap-guangzhou` | `CLS_TOPIC_ID` | `CLS_API_KEY` (header `x-cls-apikey`) | — |
| trpc-agent-go | `CLS_REGION` | `CLS_TOPIC_ID` (`CLS_LANGFUSE_TOPIC_ID` for Langfuse semantics) | `TENCENTCLOUD_SECRET_ID` / `TENCENTCLOUD_SECRET_KEY` (no API Key support) | — |
| onesuite-pilot | `--cls-endpoint 'ap-guangzhou.cls.tencentcs.com'` | `--cls-topic-id` | `--cls-api-key` | Reads install arguments, not environment variables |

When writing configuration:

- Reference variables only from `.env` or start scripts; never hard-code real values. Add `.env` to `.gitignore`.
- Call the framework SDK's `setup()` before creating agents or model clients.
- Short-lived processes (scripts, CLIs, jobs) must call `shutdown()` / `flush()` before exit; the Python agent flushes automatically on exit.

## Step 5: Run

| Method | How to run | What to see after start |
|---|---|---|
| Python agent | Prefix the start command with `agentobs-instrument`, e.g. `agentobs-instrument python app.py` | No `AgentObs: not started` warning and no `Failed to export` error |
| Framework SDK | Start the app normally | No export failures in the logs |
| onesuite-pilot | After install, **fully restart** the IDE / CLI, start a new session and send two messages | After about 1 minute, `onesuite-pilot status` shows reporting is normal |
| DSH plugin | Restart DSH | The log shows `[cls-dsh] loaded` |

The agent must actually run a task: at least one model call, ideally one tool call too.

## Step 6: Verify

1. Wait about 10 seconds (about 1 minute for onesuite-pilot).
2. Have the user open the [console](https://console.cloud.tencent.com/cls/agent/observe) → application → "Traces", filtered by application name (`service.name`) and the last 15 minutes.
3. Or run this in the Trace topic's search and analysis:

```sql
* | SELECT traceID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

4. Check the call tree (by `gen_ai.span.kind` in `attribute`): expect `agent` → `chat`, plus `tool` when a tool ran; span names look like `invoke_agent {agentName}` and `execute_tool {toolName}`. Calling a model SDK directly yields only `chat`, which is expected.
5. If the structure is in doubt, export the Span JSON and run `python scripts/validate-trace.py trace-export.json`; only `PASS` means the structure is complete.

If verification fails, look up the symptom:

| Symptom | Cause and fix |
|---|---|
| `AgentObs: not started, CLS configuration incomplete: ...` | The message lists the missing variables; set each one |
| Export returns `401` | Invalid credential, or no write permission on the target topic |
| Export returns `404` | Topic ID does not exist or does not match the region, or the credential is invalid; check topic ID and region first |
| `topic not found` / `TopicNotExist` | Endpoint region differs from the topic region |
| No error but no data in the console | Application ID used instead of topic ID, wrong time range or name filter, process exited without flush, onesuite-pilot not restarted |
| Only `chat`, no agent layer | Expected when calling a model SDK directly; if a framework is used, check that its version is supported |

More issues: [`troubleshooting.md`](troubleshooting.md).

## Report to the user

When finished, report in this format and separate "verified" from "not verified":

```text
Method: Python agent (tencentcloud-agentobs-python-agent 0.1.0b5)
Changes: added the agent to requirements.txt; start command is now agentobs-instrument python app.py; 3 variables in .env (not committed)
Verification: Trace found in the console (app my-agent-app, with invoke_agent / chat / execute_tool)  ← or "Not verified: run one task, then check"
Next: see Sessions and Dashboard in the console; for sensitive data set OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=NO_CONTENT
```

## Do not

- Write real API Keys or SecretId/SecretKey into chats, code, commits, or logs.
- Verify onboarding in the [demo environment](https://clsdemo.qcloud.com/cls/agent/observe); it is read-only demo data.
- Invent field names, versions, or integration methods; follow [`trace-span-spec.md`](../data-specs/trace-span-spec.md) and the integration pages.
- Tell the user onboarding is done just because the install succeeded or there was no error.
