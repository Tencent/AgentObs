# Eino SDK 接入示例（Go）

演示用 `tencentcloud-agentobs-sdk-eino-go` 把 CloudWeGo Eino 的 ADK Agent 接入 Agent 可观测。

为便于离线运行，示例内置一个返回固定回答的桩模型（`echoModel`），不依赖 OpenAI 等外部模型服务。接入真实模型时，把 `NewChatModelAgent` 的 `Model` 换成任意 `model.BaseModel[*schema.Message]` 实现即可。

## 运行前提

- Go 1.23+
- 已在 CLS 控制台 →「Agent 可观测」创建 Agent 应用，取得 Trace 日志主题 ID
- 具备目标主题 `cls:pushLog` 权限的 API Key 或 CAM 子账号密钥

## 运行

```bash
cd examples/go/eino
go mod download

# 凭证二选一：API Key（推荐）或 SecretId/SecretKey
export CLS_API_KEY='<ApiKey>'
# export TENCENTCLOUD_SECRET_ID='<SecretId>'
# export TENCENTCLOUD_SECRET_KEY='<SecretKey>'
export CLS_DEFAULT_REGION='ap-guangzhou'
export CLS_TOPIC_ID='<TopicId>'
export SERVICE_NAME='eino-adk-demo'
export SESSION_ID='eino-demo-session'
export USER_ID='demo-user'

go run .
```

运行后等待约 10 秒，到控制台「调用链」按 `eino-adk-demo` 服务名查看最新 Trace，应能看到 `enter_application → invoke_agent → react → chat` 链路；再到「会话」按 `eino-demo-session` 查看会话归组。
