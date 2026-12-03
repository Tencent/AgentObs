# Python 探针 + LangGraph ReAct 接入示例

演示用 `agentobs-instrument` 无侵入接入：不修改业务代码，在启动命令前加探针即可。业务代码使用 LangGraph ReAct Agent，可触发模型调用和工具调用，方便验证完整链路。

## 运行前提

- Python 3.10–3.14，Linux 或 macOS。
- 已创建 Agent 可观测应用，取得 Trace 日志主题 ID。
- 已配置 OpenAI 模型服务 API Key。

## 运行

```bash
cd examples/python/python-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export CLS_REGION=ap-guangzhou
export CLS_API_KEY='<ApiKey>'
export CLS_TRACE_TOPIC_ID='<TopicId>'
export OTEL_SERVICE_NAME=python-probe-demo
export OPENAI_API_KEY='<OpenAiApiKey>'
export OPENAI_MODEL='gpt-4o-mini'
export OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT='truncate'

agentobs-instrument python app.py
```

运行后到控制台「调用链」按 `python-probe-demo` 服务名查看最新 Trace。
