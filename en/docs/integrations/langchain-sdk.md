# LangChain / LangGraph SDK integration

> Install `tencentcloud-agentobs-sdk-langchain`, call `setup()` once, and LangChain callbacks and LangGraph node events are intercepted, reconstructing the `entry → agent → step → chain → chat / tool` call tree.

## Key takeaways

1. `setup()` must be called before the first `invoke()`, ideally once at startup.
2. Supports LangChain, LangGraph, and Deep Agents (optional dependency `[deepagents]`).
3. Content capture is controlled by `content_mode`, values `full` / `truncate` / `off`.
4. Parallel tool calls, nested sub-agents, and `RunnableParallel` are attributed correctly by `parent_run_id`.

## Install

```bash
pip install tencentcloud-agentobs-sdk-langchain
pip install langgraph langchain-openai
```

Deep Agents optional:

```bash
pip install 'tencentcloud-agentobs-sdk-langchain[deepagents]'
```

## Configure and initialize

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>          # recommended; or CLS_SECRET_ID / CLS_SECRET_KEY
export OPENAI_API_KEY=<OpenAiApiKey>
```

```python
from tencentcloud_agentobs_sdk_langchain import setup
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

setup()

@tool
def get_weather(city: str) -> str:
    """Query the weather for a city."""
    return {"Beijing": "Sunny 26℃"}.get(city, "Sunny 25℃")

agent = create_react_agent(ChatOpenAI(model="gpt-4o-mini"), tools=[get_weather])
result = agent.invoke({"messages": [("user", "What is the weather in Beijing?")]})
print(result["messages"][-1].content)
```

Explicit `CLSConfig` (unset fields fall back to environment variables):

```python
import os
from tencentcloud_agentobs_sdk_langchain import setup, CLSConfig

setup(CLSConfig(
    endpoint=os.environ["CLS_ENDPOINT"],
    topic_id=os.environ["CLS_TOPIC_ID"],
    api_key=os.environ.get("CLS_API_KEY"),      # falls back to SecretId/SecretKey when empty
    secret_id=os.environ.get("CLS_SECRET_ID"),
    secret_key=os.environ.get("CLS_SECRET_KEY"),
    service_name="my-langchain-app",
    content_mode="truncate",
))
```

| Param | Env var | Default | Description |
|---|---|---|---|
| endpoint | `CLS_ENDPOINT` | none | Region endpoint domain, required |
| topic_id | `CLS_TOPIC_ID` | none | Trace topic ID, required |
| api_key | `CLS_API_KEY` | none | Recommended; when set, secret_id / secret_key are ignored |
| secret_id / secret_key | `CLS_SECRET_ID` / `CLS_SECRET_KEY` | none | Used when api_key is empty |
| service_name | `CLS_SERVICE_NAME` / `OTEL_SERVICE_NAME` | `langchain-app` | Service name |
| content_mode | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` | `full` | `full` / `truncate` / `off` |
| batch_size | `CLS_BATCH_SIZE` | `32` | Spans per batch, 1–1000 |
| debug | `CLS_DEBUG` | `false` | Emit SDK logs |
| local_dump | `CLS_LOCAL_DUMP` | `false` | Also write local JSONL per batch |
| local_dump_file | `CLS_LOCAL_DUMP_FILE` | `cls_spans.jsonl` | Local JSONL path |
| user_id | `CLS_USER_ID` | none | Writes `gen_ai.user.id` |

## Call tree example

```text
entry  enter_application
└ agent  invoke_agent
  ├ step  react round_1
  │ ├ chain  call_model
  │ ├ chain  RunnableSequence
  │ │ ├ chain  Prompt
  │ │ └ chat   gpt-4o-mini
  │ ├ chain  should_continue
  │ └ tool   get_weather
  └ step  react round_2
    └ chat   gpt-4o-mini
```

## FAQ

Runnable example: [`examples/python/langchain`](../../../examples/python/langchain).

| Symptom | Fix |
|---|---|
| No Trace in console | Check `setup()` placement, endpoint format and region, topic ID, credential permission, network; use `CLS_LOCAL_DUMP=true` to separate capture vs reporting issues |
| Missing input/output or tool args | Check whether `content_mode` is `off` |
| Missing tokens or model attributes | From the model service response; cannot capture if not returned |
| Duplicate traces | Check repeated `setup()`, or multiple tracings writing the same topic |
| Parallel/sub-agent mis-attribution | SDK derives by `parent_run_id`; confirm only one initialization per process |
| SDK errors affecting business | Non-blocking; degrades on missing config, retries on 5xx, drops with backpressure on 4xx |
