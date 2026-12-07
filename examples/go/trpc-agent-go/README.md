# trpc-agent-go 接入示例（方案一：OTLP/HTTP 直传）

> 状态：片段。本目录不提供独立 `go.mod`，代码需粘贴进已有 trpc-agent-go 工程。

演示把 trpc-agent-go 的原生 OpenTelemetry `gen_ai.*` 属性经 OTLP/HTTP 直传到 Agent 可观测。适用于创建 Agent 类型应用、保留 `gen_ai.*` 语义的场景。

## 说明

本目录提供 [`main.go`](main.go) 的接入辅助片段，请在已有 trpc-agent-go 工程内复用（不单独提供 `go.mod`）。框架要求 Go 1.21+、`trpc.group/trpc-go/trpc-agent-go` v1.11.2+。

## 配置

```bash
export TENCENTCLOUD_SECRET_ID='<SecretId>'
export TENCENTCLOUD_SECRET_KEY='<SecretKey>'
export CLS_REGION='ap-guangzhou'
export CLS_TOPIC_ID='<AgentTypeTopicId>'
```

## 接入代码

在发起 Agent 请求前调用 `startOTLPExporter`，请求结束后执行返回的关闭函数。示例见 [`main.go`](main.go)。

完整说明（含方案二 Langfuse 语义转换）见 [`docs/integrations/trpc-agent-go.md`](../../../docs/integrations/trpc-agent-go.md)。
