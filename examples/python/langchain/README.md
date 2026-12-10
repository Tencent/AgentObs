# LangChain / LangGraph ReAct 接入示例

演示如何用 `tencentcloud-agentobs-sdk-langchain` 把 LangGraph ReAct Agent 接入 AgentObs。示例包含一次模型调用和一次工具调用，可在控制台看到 `agent → step → chat / tool` 完整链路。

## 运行前提

- Python 3.9+
- 已在 CLS 控制台 →「Agent 可观测」创建 Agent 应用，取得 Trace 日志主题 ID
- 具备目标主题 `cls:pushLog` 权限的 CAM 子账号密钥
- 已配置 OpenAI 模型服务 API Key

## 运行

```bash
cd examples/python/langchain
pip install -r requirements.txt

export CLS_API_KEY='<ApiKey>'           # 推荐；也可改用下面两行
# export CLS_SECRET_ID='<SecretId>'
# export CLS_SECRET_KEY='<SecretKey>'
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export OPENAI_API_KEY='<OpenAiApiKey>'
export OPENAI_MODEL='gpt-4o-mini'
export CLS_SERVICE_NAME='langchain-reagent'
export OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT='truncate'

python main.py
```

运行后等待约 10 秒，到控制台「调用链」按 `langchain-reagent` 服务名查看最新 Trace。首次运行通常包含两轮 ReAct：第 1 轮产生工具调用，第 2 轮生成最终回答。
