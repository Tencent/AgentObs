# trpc-agent-go 接入

> trpc-agent-go 提供两种接入路径：使用框架原生 OpenTelemetry GenAI 属性直接 OTLP 上报，或转换为 Langfuse 语义后经本地代理上报。按数据语义选择方案。

## 核心结论

1. 使用原生 `gen_ai.*` 属性时，创建 Agent 类型应用，选择「方案一」。
2. 已依赖 Langfuse 数据模型或语义时，创建 Langfuse 类型应用，选择「方案二」。
3. 两种方案必须使用各自应用对应的 Trace 日志主题 ID，不能混用。
4. Go 1.21 或更高版本；`trpc.group/trpc-go/trpc-agent-go` 使用 v1.11.2 或更高版本。
5. 批量上报是异步过程，进程退出前必须等待 Provider 关闭完成。

## 方案对比

| 方案 | 应用类型 | 上报路径 | 数据语义 | 适用场景 |
|---|---|---|---|---|
| 方案一 | Agent | OTLP/HTTP 直传 | 保留 `gen_ai.*` | 使用框架原生 OpenTelemetry 埋点 |
| 方案二 | Langfuse | `telemetry/langfuse` 转换后经本地回环代理 | 转为 `langfuse.observation.*` | 已依赖 Langfuse 数据模型或语义 |

## 环境变量

| 环境变量 | 必填 | 说明 |
|---|---|---|
| `TENCENTCLOUD_SECRET_ID` | 是 | 最小权限长期密钥 ID |
| `TENCENTCLOUD_SECRET_KEY` | 是 | 与 ID 配对的密钥 |
| `CLS_REGION` | 否 | Trace 主题地域；示例默认 `ap-guangzhou` |
| `CLS_TOPIC_ID` | 方案一必填 | Agent 类型应用的 Trace 主题 ID |
| `CLS_LANGFUSE_TOPIC_ID` | 方案二必填 | Langfuse 类型应用的 Trace 主题 ID |

示例：

```bash
export TENCENTCLOUD_SECRET_ID='<SecretId>'
export TENCENTCLOUD_SECRET_KEY='<SecretKey>'
export CLS_REGION='ap-guangzhou'
export CLS_TOPIC_ID='<AgentTypeTopicId>'
export CLS_LANGFUSE_TOPIC_ID='<LangfuseTypeTopicId>'
```

## 方案一：OTLP/HTTP 直传

将 OTLP/HTTP Exporter 注册到框架使用的 TracerProvider。以下示例保留 `gen_ai.*` 属性：

```go
package main

import (
    "context"
    "encoding/base64"
    "fmt"
    "os"

    otlptracehttp "go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracehttp"
    sdktrace "go.opentelemetry.io/otel/sdk/trace"
    atrace "trpc.group/trpc-go/trpc-agent-go/telemetry/trace"
)

func startOTLPExporter(ctx context.Context, topicID string) (func(context.Context) error, error) {
    secretID := os.Getenv("TENCENTCLOUD_SECRET_ID")
    secretKey := os.Getenv("TENCENTCLOUD_SECRET_KEY")
    if topicID == "" || secretID == "" || secretKey == "" {
        return nil, fmt.Errorf("missing topic ID or credentials")
    }
    region := os.Getenv("CLS_REGION")
    if region == "" {
        region = "ap-guangzhou"
    }
    auth := base64.StdEncoding.EncodeToString([]byte(secretID + ":" + secretKey))
    exporter, err := otlptracehttp.New(ctx,
        otlptracehttp.WithEndpoint(region+".cls.tencentcs.com"),
        otlptracehttp.WithURLPath("/v1/traces"),
        otlptracehttp.WithHeaders(map[string]string{
            "Authorization": "Basic " + auth,
            "topic_id":      topicID,
        }),
    )
    if err != nil {
        return nil, err
    }
    processor := sdktrace.NewBatchSpanProcessor(exporter)
    if provider, ok := atrace.TracerProvider.(*sdktrace.TracerProvider); ok && provider != nil {
        provider.RegisterSpanProcessor(processor)
        return provider.Shutdown, nil
    }
    provider := sdktrace.NewTracerProvider(
        sdktrace.WithSampler(sdktrace.AlwaysSample()),
        sdktrace.WithSpanProcessor(processor),
    )
    atrace.TracerProvider = provider
    atrace.Tracer = provider.Tracer("trpc-agent-app")
    return provider.Shutdown, nil
}
```

在发起 Agent 请求前初始化：

```go
ctx := context.Background()
clean, err := startOTLPExporter(ctx, os.Getenv("CLS_TOPIC_ID"))
if err != nil {
    log.Printf("OTLP exporter init failed: %v", err)
    return
}
defer func() {
    shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
    defer cancel()
    if err := clean(shutdownCtx); err != nil {
        log.Printf("OTLP exporter shutdown failed: %v", err)
    }
}()
```

示例使用全量采样，适合接入验证。生产环境应按业务调整采样策略；复用已有 Provider 时保留其原采样配置。返回的关闭函数会关闭整个 Provider，应在全部请求结束后调用。

## 方案二：Langfuse 语义转换 + 本地代理

框架的 `telemetry/langfuse` 包会转换语义。主要映射如下：

| 转换项 | 说明 |
|---|---|
| Span 类型 | `invoke_agent`、`chat`、`execute_tool`、`workflow` 分别转为 `agent`、`generation`、`tool`、`chain` |
| 输入输出 | `gen_ai.input.messages` / `gen_ai.output.messages` 转为 Langfuse input / output |
| Token 用量 | 转为 `langfuse.observation.usage_details`，分桶取决于模型提供方 |
| 会话与用户 | 从 baggage 写入 `langfuse.session.id`、`langfuse.user.id` |
| 根 Span 用量 | 转换链路移除根 Span 的 Usage 属性，避免重复聚合 |

部分实现请求 `/api/public/otel/v1/traces`。不能仅替换 Host，需通过本地代理改写路径为 `/v1/traces` 并添加 `topic_id` 头：

```text
trpc-agent-go 埋点
  → telemetry/langfuse 语义转换
  → 本地回环代理：改写路径、添加 topic_id、透传 Authorization
  → https://<region>.cls.tencentcs.com/v1/traces
```

```go
package main

import (
    "context"
    "fmt"
    "log"
    "net"
    "net/http"
    "net/http/httputil"
    "net/url"
    "os"
    "time"

    "trpc.group/trpc-go/trpc-agent-go/telemetry/langfuse"
)

func startLangfuseExporter(ctx context.Context, topicID string) (func(context.Context) error, error) {
    secretID := os.Getenv("TENCENTCLOUD_SECRET_ID")
    secretKey := os.Getenv("TENCENTCLOUD_SECRET_KEY")
    if topicID == "" || secretID == "" || secretKey == "" {
        return nil, fmt.Errorf("missing topic ID or credentials")
    }
    region := os.Getenv("CLS_REGION")
    if region == "" {
        region = "ap-guangzhou"
    }
    addr, server, err := startLoopbackProxy(region, topicID)
    if err != nil {
        return nil, err
    }
    clean, err := langfuse.Start(ctx,
        langfuse.WithHost(addr),
        langfuse.WithPublicKey(secretID),
        langfuse.WithSecretKey(secretKey),
        langfuse.WithInsecure(),
    )
    if err != nil {
        _ = server.Close()
        return nil, err
    }
    return func(shutdownCtx context.Context) error {
        exportErr := clean(shutdownCtx)
        proxyErr := server.Shutdown(shutdownCtx)
        if exportErr != nil {
            return exportErr
        }
        return proxyErr
    }, nil
}

func startLoopbackProxy(region, topicID string) (string, *http.Server, error) {
    target, err := url.Parse("https://" + region + ".cls.tencentcs.com")
    if err != nil {
        return "", nil, err
    }
    proxy := httputil.NewSingleHostReverseProxy(target)
    originalDirector := proxy.Director
    proxy.Director = func(r *http.Request) {
        originalDirector(r)
        r.URL.Path = "/v1/traces"
        r.URL.RawPath = ""
        r.Host = target.Host
        r.Header.Set("topic_id", topicID)
    }
    listener, err := net.Listen("tcp", "127.0.0.1:0")
    if err != nil {
        return "", nil, err
    }
    server := &http.Server{Handler: proxy, ReadHeaderTimeout: 5 * time.Second}
    go func() {
        if err := server.Serve(listener); err != nil && err != http.ErrServerClosed {
            log.Printf("loopback proxy stopped: %v", err)
        }
    }()
    return listener.Addr().String(), server, nil
}
```

`WithInsecure()` 仅应用到本地回环连接；代理到目标 Endpoint 使用 HTTPS。代理只监听 `127.0.0.1`，不要开放到公网或作为通用代理使用。

## 验证

1. 启动应用，触发一次包含模型或工具调用的请求。
2. 等待 Provider 关闭完成，避免最后一批 Span 丢失。
3. 进入应用「调用链」，检查 Agent、模型、工具 Span 的父子关系、耗时和输入输出。
4. 在「仪表盘」查看请求数、耗时和 Token 用量。

基础查询示例：

```sql
* | SELECT traceID, name, duration ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

不同应用类型的字段结构不同。若字段不存在，请根据实际记录和索引配置调整。

## 常见问题

| 现象 | 处理 |
|---|---|
| 应用正常但无 Trace | 确认触发了模型/工具调用，Span 已结束，Provider 已关闭，主题、地域、凭证和索引正确 |
| 单独创建主题后应用列表无应用 | 主题不是应用；应先通过应用接入或 `CreateAgentApplication` 创建应用，再使用返回的 Trace 主题 ID |
| Langfuse 直传返回 404 | 请求路径不是 `/v1/traces`；使用方案二的本地代理改写路径并添加 `topic_id` |
| 需要同时向 Langfuse 和本产品上报 | 避免多个组件覆盖全局 Tracer。可复用 `sdktrace.TracerProvider`，先初始化 Langfuse，再 `RegisterSpanProcessor` 注册第二个 Exporter；统一管理关闭时机 |
| OTLP 鉴权失败 | 请求头应为 `Authorization: Basic base64(SecretId + ":" + SecretKey)` 和 `topic_id: <TopicId>`；示例不含 STS Token |

