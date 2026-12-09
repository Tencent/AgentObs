# Python agent integration

> The Python agent is the non-invasive integration. Install it, configure environment variables, prefix the launch command with `agentobs-instrument`, and model calls, tool calls, and agent reasoning turns are captured with no business-code changes.

## Key takeaways

1. Supports Python 3.10–3.14 on Linux or macOS; Windows is not supported yet.
2. Automatically captures installed frameworks whose versions are supported; one install covers multiple frameworks and model SDKs.
3. Authentication supports API Key or SecretId/SecretKey; API Key is recommended and `CLS_API_KEY` takes priority over SecretId/SecretKey.
4. Region, Trace log topic ID, and one valid credential are required; on incomplete config, the app still starts but nothing is reported.
5. Data is reported asynchronously in the background; the default max wait for an underfilled batch is about 5 seconds.
6. By default, disables OpenAI Agents SDK from uploading traces to its official platform, avoiding requests and keys leaving the environment.

## Supported scope

| Framework / SDK | Supported version |
|---|---|
| OpenAI SDK | `openai >= 1.26` |
| OpenAI Agents SDK | `openai-agents >= 0.3.3` |
| Anthropic SDK | `anthropic >= 0.51, < 3` |
| LangChain / LangGraph | `langchain-core >= 0.2.3`; `langgraph >= 1.0.3` |
| AgentScope | `agentscope >= 1.0.8, < 2`; `>= 2.0.8, < 3` |
| LiteLLM | `litellm >= 1.53.1` |
| Google ADK | `google-adk >= 1.23` |
| Claude Agent SDK | `claude-agent-sdk >= 0.1.48` |

When a framework version is below the supported range, installation does not fail, but the framework is not captured at runtime. The startup summary records `skipped: DependencyConflict` with the actual version; other recognized plugins keep working.

## Install the agent

Install into the virtualenv the app uses:

```bash
/path/to/venv/bin/pip install tencentcloud-agentobs-python-agent
```

Check dependency changes before installing:

```bash
/path/to/venv/bin/pip install --dry-run tencentcloud-agentobs-python-agent
```

Offline: download and run the install package:

```bash
curl -O https://onesuite-pilot-1254139626.cos.ap-shanghai.myqcloud.com/agentobs-python-agent/latest/tencentcloud-agentobs-python-agent.tar.gz
tar -xzf tencentcloud-agentobs-python-agent.tar.gz
cd tencentcloud-agentobs-python-agent-*
./install.sh --python /path/to/venv/bin/python
```

Install script args:

| Arg | Effect |
|---|---|
| `--python PATH` | Install into the specified Python environment |
| `--check-only` | Only list dependencies to upgrade/downgrade, no install |
| `--yes` | Do not ask on dependency changes |

Notes:

- Environments with `wrapt` 2.x will be downgraded to 1.x; the agent is not yet compatible with `wrapt` 2.x.
- PyPI currently has only a pre-release (0.1.0b5). A plain `pip install tencentcloud-agentobs-python-agent` installs it; `--pre` is not needed.
- After install, `agentobs-instrument` appears in the venv `bin/` directory.
- Upgrade with `pip install -U tencentcloud-agentobs-python-agent`, then restart the app.
- Temporarily disable with `AGENTOBS_ENABLED=false`, no uninstall needed.

## Configure environment variables

After creating an Agent Observability application, copy the Trace log topic ID from "Quick onboarding".

API Key:

```bash
export CLS_REGION=ap-guangzhou
export CLS_API_KEY=<ApiKey>
export CLS_TRACE_TOPIC_ID=<TopicId>
export OTEL_SERVICE_NAME=my-agent-app
```

SecretId/SecretKey:

```bash
export CLS_REGION=ap-guangzhou
export CLS_SECRET_ID=<SecretId>
export CLS_SECRET_KEY=<SecretKey>
export CLS_TRACE_TOPIC_ID=<TopicId>
export OTEL_SERVICE_NAME=my-agent-app
```

| Item | Env var | Required | Description |
|---|---|---|---|
| Region | `CLS_REGION` | yes | Must match the Trace log topic region |
| Trace topic | `CLS_TRACE_TOPIC_ID` | yes | The log topic ID, not the application ID |
| API Key | `CLS_API_KEY` | one of API Key / long-term key | Recommended; higher priority than long-term key |
| Long-term key | `CLS_SECRET_ID` / `CLS_SECRET_KEY` | one of API Key / long-term key | Use a least-privilege sub-account credential |
| App name | `OTEL_SERVICE_NAME` | recommended | Used for console filtering; use different names per app |
| Network | `CLS_NETWORK` | no | Default `internet`; set `intranet` for private cloud |

To also collect metrics and run records, optionally set `CLS_METRIC_TOPIC_ID` and `CLS_LOG_TOPIC_ID`; not required for trace collection.

## Start and verify

Prefix the launch command with `agentobs-instrument`:

```bash
agentobs-instrument python app.py
```

Then run an agent task containing a model call, ideally also a tool call. After about 10 seconds, enter the Agent Observability application, filter by `OTEL_SERVICE_NAME`, open "Traces", and check for `enter_application`, `invoke_agent`, `react round_N`, `chat`, `execute_tool` Spans.

Typical call tree:

```text
enter_application              one-turn entry: user input, final answer, session ID
└─ invoke_agent                agent: model call count, tool call count, total tokens
   ├─ react round_1            round 1
   │  ├─ chat                  model call: input/output, tokens, latency, TTFT
   │  └─ execute_tool          tool call: arguments, result, latency, failure reason
   └─ react round_2
      └─ chat
```

## Session association and content control

Without an explicit session, each turn auto-generates a session ID. Group multiple turns of the same session:

```python
from tencentcloud.agentobs.api import set_session

with set_session("sessionID", user_id="userID", user_name="userName"):
    result = agent.invoke(...)
```

The agent captures prompts, model outputs, tool arguments, and results by default. To handle sensitive data, disable message content capture:

```bash
export OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=NO_CONTENT
```

Tokens, latency, status, and IDs are still kept.

## FAQ

| Symptom | Fix |
|---|---|
| Startup prints `AgentObs: not started, CLS configuration incomplete` | Check `CLS_REGION`, `CLS_TRACE_TOPIC_ID`, and `CLS_API_KEY` or `CLS_SECRET_ID`/`CLS_SECRET_KEY` |
| `Failed to export span batch code: 401` | Check API Key or long-term key validity and write permission on the target topic |
| `Failed to export code: 400` and other 4xx | Check Trace topic ID, region; if a metric topic is configured, check its type |
| `Failed to export span batch code: 404` | Topic ID does not exist or does not match `CLS_REGION`, or the credential is invalid; check topic ID and region first |
| No Trace in console | Check whether app ID was used instead of topic ID, topic bound to app, region matches, credential write permission, network reachable, time range and app-name filter correct |
| Framework plugin shows `skipped` | Check framework version or dependencies against the support range; see the same startup summary line |
| Only model calls, no agent layer | Expected when calling model SDKs directly without an agent framework |
