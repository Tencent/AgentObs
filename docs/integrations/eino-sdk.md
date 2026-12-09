# Eino SDK 接入

> Eino 是 CloudWeGo 开源的 Go 语言 AI 应用框架。引入 SDK 后注册 Callback Handler，即可自动采集 ADK Runner、Graph / Chain / Workflow 的回调数据，并通过 OTLP/HTTP 上报。

## 核心结论

1. Go 1.23 及以上，CloudWeGo Eino v0.9.x。
2. 通过 `NewHandler` 创建 Handler，再注册到 ADK、Graph / Chain / Workflow 或全局 callbacks。
3. 使用 ADK 时，必须把事件迭代器消费完，Agent Span 才会结束。
4. 进程退出前必须调用 `Shutdown`，为流式回调预留足够超时。
5. 内置导出器使用 OTLP/HTTP（protobuf，gzip），API Key 走 `x-cls-apikey` 请求头、SecretId/SecretKey 走 HTTP Basic，均携带 `topic_id` 请求头。

## 安装与导入

```bash
go get github.com/TencentCloud/tencentcloud-agentobs-sdk-eino-go
```

```go
import agentobs "github.com/TencentCloud/tencentcloud-agentobs-sdk-eino-go"
```

## 配置环境变量

```bash
export CLS_API_KEY=<ApiKey>            # 推荐；也可改用下面的 SecretId/SecretKey
# export TENCENTCLOUD_SECRET_ID=<SecretId>
# export TENCENTCLOUD_SECRET_KEY=<SecretKey>
export CLS_DEFAULT_REGION=ap-guangzhou
export CLS_TOPIC_ID=<TopicId>
```

| 配置项 | 环境变量 | 必填 | 说明 |
|---|---|---|---|
| Region | `CLS_DEFAULT_REGION` | 未设置 Endpoint 时必填 | 地域，例如 `ap-guangzhou` |
| TopicID | `CLS_TOPIC_ID` | 是 | Trace 日志主题 ID，不填应用 ID |
| APIKey | `CLS_API_KEY` | 二选一 | 推荐，`x-cls-apikey` 鉴权；优先级高于 SecretID/SecretKey |
| SecretID / SecretKey | `TENCENTCLOUD_SECRET_ID` / `TENCENTCLOUD_SECRET_KEY` | 二选一 | HTTP Basic 鉴权 |
| Endpoint | 无 | 否 | 自定义上报地址，未带路径时补 `/v1/traces` |
| Intranet | 无 | 否 | 设为 `true` 使用内网域名 |
| CrossRegion | 无 | 否 | 跨地域上报时填写目标地域 |
| ServiceName | 无 | 否 | `service.name`，默认 `eino-agent` |
| Environment | 无 | 否 | `deployment.environment.name` |
| Release | 无 | 否 | `service.version` |
| SampleRate | 无 | 否 | 按 Trace ID 采样，`[0,1]`，默认 `1` |
| DisableContentCapture | 无 | 否 | 设为 `true` 不采集消息内容、工具参数和检索文档 |

默认按地域拼接公网地址 `https://{region}.cls.tencentcs.com/v1/traces`；`Intranet: true` 时改用内网域名 `{region}.cls.tencentyun.com`。

## 初始化 Handler

```go
handler, err := agentobs.NewHandler(ctx, &agentobs.Config{
    ServiceName: "customer-support-agent",
    Environment: "production",
    Release:     "v1.4.0",
})
if err != nil {
    log.Fatal(err)
}
defer func() {
    shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
    defer cancel()
    _ = handler.Shutdown(shutdownCtx)
}()
```

## 注册方式

### ADK Agent

```go
agent, err := adk.NewChatModelAgent(ctx, &adk.ChatModelAgentConfig{
    Name:        "support",
    Description: "answers customer questions",
    Model:       chatModel,
})
if err != nil {
    log.Fatal(err)
}
runner := adk.NewRunner(ctx, adk.RunnerConfig{Agent: agent, EnableStreaming: true})

traceCtx := handler.StartTrace(ctx,
    agentobs.WithSessionID("conversation-42"),
    agentobs.WithTurnIndex(3),
    agentobs.WithUserID("user-1001"),
    agentobs.WithEntryType("api"),
)
events := runner.Query(traceCtx, "Where is my order?", adk.WithCallbacks(handler))
for {
    event, ok := events.Next()
    if !ok {
        break
    }
    if event.Err != nil {
        log.Printf("agent error: %v", event.Err)
        continue
    }
    if output := event.Output; output != nil && output.MessageOutput != nil {
        if _, err := output.MessageOutput.GetMessage(); err != nil {
            log.Printf("read message: %v", err)
        }
    }
}
handler.EndTrace(traceCtx, "")
```

### Graph / Chain / Workflow

```go
chain, err := compose.NewChain[[]*schema.Message, *schema.Message]().
    AppendChatModel(chatModel).
    Compile(ctx, compose.WithGraphName("qa"))
if err != nil {
    log.Fatal(err)
}
traceCtx := handler.StartTrace(ctx, agentobs.WithUserID("user-1001"))
defer handler.EndTrace(traceCtx, "")
if _, err := chain.Invoke(traceCtx, []*schema.Message{schema.UserMessage("hi")}, compose.WithCallbacks(handler)); err != nil && !errors.Is(err, context.Canceled) {
    log.Printf("invoke: %v", err)
}
```

### 全局注册

```go
callbacks.AppendGlobalHandlers(handler)
```

全局注册后无需每次传入 `WithCallbacks`；仍需在进程退出前调用 `handler.Shutdown`。

## 会话与用户

| 选项 | 说明 |
|---|---|
| WithSessionID | 设置 `gen_ai.session.id`；未设置时默认取 Trace ID |
| WithTurnID | 直接设置 `gen_ai.turn.id`，设置后忽略 WithTurnIndex |
| WithTurnIndex | 未设置 WithTurnID 且索引大于 0 时，生成 `{sessionID}:t{index}` |
| WithUserID / WithUserName | 设置用户 ID 和用户名 |
| WithEntryType | 入口类型，如 `api` / `cli` / `im`，默认 `sdk` |
| WithInput / WithInputMessages | 写入口 Span 输入；未设置时取首次观察到的 user 消息 |
| WithAttributes | 为 Trace 下所有 Span 添加自定义字符串属性 |
| WithTraceID | 指定 32 位十六进制 Trace ID；仅 SDK 自建 TracerProvider 生效 |

`EndTrace(ctx, output)` 写最终回答并结束入口 Span。`output` 传空时优先用最外层 Agent 输出，其次用最后一次模型输出；重复调用安全，保留第一次非空输出。

## 采样、内容与错误

- `SampleRate` 按 Trace ID 采样，超出 `[0,1]` 时 `NewHandler` 报错；`0` 和 `1` 均保留全部 Trace。
- `DisableContentCapture=true` 不采集消息内容、工具参数和检索文档，仍保留 Token、耗时和 ID。
- 可通过 `MaskFunc` 在导出前脱敏；脱敏发生在长度截断之前。
- `MaxAttributeValueLength` 默认 256 KiB，`MaxSpanAttributeBytes` 默认 1,000,000 字节；负数表示不限制。
- 失败 Chat、Tool 标记 ERROR；Chat 失败时其 Step 也标记 ERROR。
- `context.Canceled` 记为 `eino.status=cancelled`，中断/恢复记为 `interrupted`，不设 ERROR。
- ADK 的 `WillRetryError` 只记录在 `eino.retry.events`，不算失败。

## 验证

1. 运行一次包含模型和工具调用的请求。
2. 确认 ADK 事件迭代器消费完，请求结束后调用 `EndTrace`。
3. 退出前调用 `Shutdown` 或查询前 `Flush`；数据为异步批量导出，等待至少一个刷新周期。
4. 在应用「调用链」检查 Agent、模型、工具 Span 的父子关系和耗时。

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

## 常见问题

完整可运行示例见 [`examples/go/eino`](../../examples/go/eino)（内置桩模型，不依赖外部模型服务）。

| 现象 | 处理 |
|---|---|
| `NewHandler` 返回 topic ID / credentials / region required | 补齐 `CLS_TOPIC_ID` 与 `CLS_API_KEY`（或 `TENCENTCLOUD_SECRET_ID/KEY`），未自定义 Endpoint 时补 `CLS_DEFAULT_REGION` |
| 控制台无 Trace | 确认注册了 Handler、地域一致、主题是日志主题而非应用 ID、凭证有写权限、网络可访问接入点、事件迭代器消费完、已 `EndTrace`、已 `Shutdown`/`Flush` |
| 只有部分对话的 Trace | 检查 `SampleRate` 是否在 `(0,1)`；观察 `sampled_out_spans` 或 `queue_full_spans` |
| 缺输入输出或工具参数 | 检查 `DisableContentCapture` 和 `MaskFunc` |
| 缺模型名 / temperature | 模型组件是否上报 `model.CallbackInput`；Eino 自动注入的回调通常只带 messages |
| Agent Span 不结束 | ADK 必须把事件迭代器完整消费完，流式消息也读取完 |
| `http endpoint requires Config.Insecure` | `Endpoint` 用 `http://` 时需 `Insecure: true`，仅限本地调试 |
| 日志出现 `processor_stopped_spans` | 有 Span 在 `Shutdown` 后才结束；确保业务请求完成后再 Shutdown，并留足超时 |

