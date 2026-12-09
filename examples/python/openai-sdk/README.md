# OpenAI SDK 接入示例（Python 探针）

演示用 Python 探针无侵入采集原生 OpenAI SDK 的模型调用与工具调用，无需改动业务代码。

## 原理

`agentobs-instrument` 启动时自动插桩 `openai` 客户端，把模型调用上报为 `chat` Span。本示例只发起一次带 `tools` 定义的模型调用、不实际执行工具，因此不会产生 `tool` Span；需要工具调用链路请看 `python/python-agent`。

## 依赖

需要 Python 3.10+，Linux 或 macOS：

```bash
pip install -r requirements.txt
```

## 配置

```bash
# 上报配置
export CLS_REGION=ap-guangzhou
export CLS_API_KEY=<ApiKey>
export CLS_TRACE_TOPIC_ID=<TopicId>
export OTEL_SERVICE_NAME=openai-sdk-demo

# 模型配置（任意 OpenAI 兼容服务）
export OPENAI_API_KEY=<OpenAIApiKey>
export OPENAI_BASE_URL=https://api.openai.com/v1   # 可选，OpenAI 兼容服务填其地址
export OPENAI_MODEL=gpt-4o-mini                    # 可选
```

> `CLS_API_KEY` 优先级高于 `CLS_SECRET_ID` / `CLS_SECRET_KEY`，两者二选一即可。

## 运行

```bash
agentobs-instrument python main.py
```

等待约 10 秒，进入 Agent 可观测应用按 `OTEL_SERVICE_NAME` 筛选查看调用链。
