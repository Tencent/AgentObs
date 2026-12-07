# OpenAI SDK 接入示例（Python 探针）

演示用 Python 探针无侵入采集原生 OpenAI SDK 的模型调用与工具调用，无需改动业务代码。

## 原理

`agentobs-instrument` 启动时自动插桩 `openai` 客户端，把模型调用和函数调用上报为 `chat` / `tool` Span。

## 配置

```bash
export CLS_REGION=ap-guangzhou
export CLS_API_KEY=<ApiKey>
export CLS_TRACE_TOPIC_ID=<TopicId>
export OTEL_SERVICE_NAME=openai-sdk-demo
```

> `CLS_API_KEY` 优先级高于 `CLS_SECRET_ID` / `CLS_SECRET_KEY`，两者二选一即可。

## 运行

```bash
agentobs-instrument python main.py
```

等待约 10 秒，进入 Agent 可观测应用按 `OTEL_SERVICE_NAME` 筛选查看调用链。
