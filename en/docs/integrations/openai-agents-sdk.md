# OpenAI Agents SDK integration

> Install `tencentcloud-agentobs-sdk-openai-agent`, call `setup()` before the first `Runner.run()` / `Runner.run_sync()`, and agents, reasoning turns, model calls, tool calls, and sub-agents are captured automatically.

## Key takeaways

1. One `setup()` completes instrumentation; existing agent code is unchanged.
2. `setup()` must run before the first agent run, ideally once, to avoid duplicate traces.
3. Supports passing `CLSConfig` explicitly, or `setup()` reading everything from environment variables.
4. The observability path is non-blocking: degrades with diagnostics on missing config, buffers and retries on network errors.

## Install and configure

```bash
pip install tencentcloud-agentobs-sdk-openai-agent
```

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>          # recommended; or CLS_SECRET_ID / CLS_SECRET_KEY
export OPENAI_API_KEY=<OpenAiApiKey>
```

| Env var | Required | Description |
|---|---|---|
| `CLS_ENDPOINT` | yes | Region endpoint domain, same region as the Trace topic, no scheme or path |
| `CLS_TOPIC_ID` | yes | Trace log topic ID, not application ID |
| `CLS_API_KEY` | one of two | Recommended; when set, `CLS_SECRET_ID` / `CLS_SECRET_KEY` are ignored |
| `CLS_SECRET_ID` / `CLS_SECRET_KEY` | one of two | Used when no API Key is set |
| `OPENAI_API_KEY` | yes | OpenAI model service API key |

## Initialize capture

```python
import os
from tencentcloud_agentobs_sdk_openai_agent import CLSConfig, setup

setup(
    CLSConfig(
        endpoint=os.environ["CLS_ENDPOINT"],
        topic_id=os.environ["CLS_TOPIC_ID"],
        api_key=os.environ.get("CLS_API_KEY"),      # falls back to SecretId/SecretKey when empty
        secret_id=os.environ.get("CLS_SECRET_ID"),
        secret_key=os.environ.get("CLS_SECRET_KEY"),
    )
)
```

```python
from tencentcloud_agentobs_sdk_openai_agent import setup
from agents import Agent, Runner

setup()

agent = Agent(
    name="assistant",
    instructions="You are a helpful assistant.",
    model="gpt-4o",
)

result = Runner.run_sync(agent, "What is the weather in Beijing?")
print(result.final_output)
```

## Verification

1. Run a task containing a model call, ideally triggering a tool call too.
2. Open "Traces" in the application and choose the time range.
3. Open the latest Trace and check Agent, Step, Chat, Tool, or Embedding Spans.
4. Click a Span for latency, status, input/output, token usage, and request parameters.

## FAQ

Runnable example: [`examples/python/openai-agents`](../../../examples/python/openai-agents).

| Symptom | Fix |
|---|---|
| No Trace in console | Confirm `setup()` before first run; region, topic ID, credentials, network correct; wait one refresh cycle |
| Missing message or tool content | Check content capture is not `off`; when off, call tree, tokens, latency, status still report |
| Duplicate traces | Check repeated `setup()`, or multiple components writing the same topic |
| Sub-agent not in the call tree | Confirm the sub-agent runs via standard APIs within the Runner's Trace lifecycle |
| Does reporting failure affect business | Non-blocking; degrades with diagnostics on missing config, buffers and retries on network errors |
