# LangChain / LangGraph SDK 接入

> 安装 `tencentcloud-agentobs-sdk-langchain` 后调用一次 `setup()`，即可拦截 LangChain 回调和 LangGraph 节点事件，还原 `entry → agent → step → chain → chat / tool` 调用树。

## 核心结论

1. `setup()` 必须在首次 `invoke()` 前调用，建议只在启动入口调用一次。
2. 支持 LangChain、LangGraph 和 Deep Agents（可选依赖 `[deepagents]`）。
3. 内容采集用 `content_mode` 控制，取值 `full` / `truncate` / `off`。
4. 并行工具调用、嵌套子 Agent 和 `RunnableParallel` 均按 `parent_run_id` 正确归属。

## 安装

```bash
pip install tencentcloud-agentobs-sdk-langchain
pip install langgraph langchain-openai
```

Deep Agents 可选：

```bash
pip install 'tencentcloud-agentobs-sdk-langchain[deepagents]'
```

## 配置与初始化

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>          # 推荐；也可改用 CLS_SECRET_ID / CLS_SECRET_KEY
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
    """查询城市天气。"""
    return {"北京": "晴 26℃"}.get(city, "晴 25℃")

agent = create_react_agent(ChatOpenAI(model="gpt-4o-mini"), tools=[get_weather])
result = agent.invoke({"messages": [("user", "北京天气怎么样？")]})
print(result["messages"][-1].content)
```

显式传 `CLSConfig`（未填字段回退环境变量）：

```python
import os
from tencentcloud_agentobs_sdk_langchain import setup, CLSConfig

setup(CLSConfig(
    endpoint=os.environ["CLS_ENDPOINT"],
    topic_id=os.environ["CLS_TOPIC_ID"],
    api_key=os.environ.get("CLS_API_KEY"),      # 为空时回落到 SecretId/SecretKey
    secret_id=os.environ.get("CLS_SECRET_ID"),
    secret_key=os.environ.get("CLS_SECRET_KEY"),
    service_name="my-langchain-app",
    content_mode="truncate",
))
```

| 参数 | 环境变量 | 默认 | 说明 |
|---|---|---|---|
| endpoint | `CLS_ENDPOINT` | 无 | 地域接入点域名，必填 |
| topic_id | `CLS_TOPIC_ID` | 无 | Trace 主题 ID，必填 |
| api_key | `CLS_API_KEY` | 无 | 推荐；设置后忽略 secret_id / secret_key |
| secret_id / secret_key | `CLS_SECRET_ID` / `CLS_SECRET_KEY` | 无 | api_key 为空时使用 |
| service_name | `CLS_SERVICE_NAME` / `OTEL_SERVICE_NAME` | `langchain-app` | 服务名 |
| content_mode | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` | `full` | `full` / `truncate` / `off` |
| batch_size | `CLS_BATCH_SIZE` | `32` | 每批 Span 数，1–1000 |
| debug | `CLS_DEBUG` | `false` | 输出 SDK 日志 |
| local_dump | `CLS_LOCAL_DUMP` | `false` | 每批同时写本地 JSONL |
| local_dump_file | `CLS_LOCAL_DUMP_FILE` | `cls_spans.jsonl` | 本地 JSONL 路径 |
| user_id | `CLS_USER_ID` | 无 | 写入 `gen_ai.user.id` |

## 调用树示例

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

## 常见问题

完整可运行示例见 [`examples/python/langchain`](../../examples/python/langchain)。

| 现象 | 处理 |
|---|---|
| 控制台无 Trace | 检查 `setup()` 位置、Endpoint 格式与地域、主题 ID、凭证权限、网络；`CLS_LOCAL_DUMP=true` 区分采集/上报问题 |
| 缺输入输出或工具参数 | 检查 `content_mode` 是否 `off` |
| 缺 Token 或模型属性 | 来自模型服务返回；模型未返回时无法采集 |
| 重复 Trace | 检查是否重复 `setup()`，或同时启用其他 Tracing 写同一主题 |
| 并行/子 Agent 归属不准 | SDK 按 `parent_run_id` 推导；确认同一进程只初始化一次 |
| SDK 异常影响业务 | 不阻断；配置缺失降级，5xx 重试，4xx 丢弃并背压 |
