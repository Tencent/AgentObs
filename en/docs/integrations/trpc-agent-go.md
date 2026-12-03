# trpc-agent-go integration

> trpc-agent-go offers two integration paths: use the framework's native OpenTelemetry GenAI attributes for direct OTLP export, or convert to Langfuse semantics and report through a local proxy. Choose by data semantics.

## Key takeaways

1. With native `gen_ai.*` attributes, create an Agent-type application and choose "Option 1".
2. Already depending on the Langfuse data model or semantics, create a Langfuse-type application and choose "Option 2".
3. Each option must use its own application's Trace log topic ID; never mix them.
4. Go 1.21+; `trpc.group/trpc-go/trpc-agent-go` v1.11.2 or higher.
5. Batch export is asynchronous; wait for the Provider to finish closing before process exit.

## Option comparison

| Option | Application type | Report path | Data semantics | Scenario |
|---|---|---|---|---|
| Option 1 | Agent | OTLP/HTTP direct export | Keeps `gen_ai.*` | Using the framework's native OpenTelemetry instrumentation |
| Option 2 | Langfuse | `telemetry/langfuse` conversion via a local loopback proxy | Converts to `langfuse.observation.*` | Already depending on Langfuse data model or semantics |

## Environment variables

| Env var | Required | Description |
|---|---|---|
| `TENCENTCLOUD_SECRET_ID` | yes | Least-privilege long-term key ID |
| `TENCENTCLOUD_SECRET_KEY` | yes | Key paired with the ID |
| `CLS_REGION` | no | Trace topic region; example defaults to `ap-guangzhou` |
| `CLS_TOPIC_ID` | Option 1 required | Trace topic ID of the Agent-type application |
| `CLS_LANGFUSE_TOPIC_ID` | Option 2 required | Trace topic ID of the Langfuse-type application |

Example:

```bash
export TENCENTCLOUD_SECRET_ID='<SecretId>'
export TENCENTCLOUD_SECRET_KEY='<SecretKey>'
export CLS_REGION='ap-guangzhou'
export CLS_TOPIC_ID='<AgentTypeTopicId>'
export CLS_LANGFUSE_TOPIC_ID='<LangfuseTypeTopicId>'
```

## Option 1: OTLP/HTTP direct export

Register the OTLP/HTTP exporter on the TracerProvider the framework uses. The following keeps `gen_ai.*` attributes:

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

Initialize before the agent request:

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

The example uses full sampling, suitable for integration verification. In production adjust the sampling strategy; when reusing an existing Provider, keep its original sampling config. The returned close function closes the whole Provider and should be called after all requests complete.

## Option 2: Langfuse semantic conversion + local proxy

The framework's `telemetry/langfuse` package converts semantics. Main mappings:

| Conversion | Description |
|---|---|
| Span type | `invoke_agent`, `chat`, `execute_tool`, `workflow` map to `agent`, `generation`, `tool`, `chain` |
| Input/output | `gen_ai.input.messages` / `gen_ai.output.messages` map to Langfuse input / output |
| Token usage | Maps to `langfuse.observation.usage_details`, bucketing depends on the model provider |
| Session and user | Written from baggage to `langfuse.session.id`, `langfuse.user.id` |
| Root Span usage | The conversion removes the root Span's Usage attribute to avoid double aggregation |

Some implementations request `/api/public/otel/v1/traces`. You cannot just replace the Host; a local proxy must rewrite the path to `/v1/traces` and add the `topic_id` header:

```text
trpc-agent-go instrumentation
  → telemetry/langfuse semantic conversion
  → local loopback proxy: rewrite path, add topic_id, forward Authorization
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

`WithInsecure()` applies only to the local loopback connection; the proxy uses HTTPS to the target endpoint. The proxy listens only on `127.0.0.1`; do not expose it publicly or use it as a general proxy.

## Verification

1. Start the app and trigger a request containing model or tool calls.
2. Wait for the Provider to finish closing, avoiding losing the final batch.
3. In the application "Traces", check parent-child relations, latency, and input/output of agent, model, and tool Spans.
4. On the "Dashboard", check request count, latency, and token usage.

Basic query:

```sql
* | SELECT traceID, name, duration ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

Field structure differs by application type. If a field does not exist, adjust per the actual records and index config.

## FAQ

| Symptom | Fix |
|---|---|
| App runs but no Trace | Confirm model/tool calls were triggered, Spans ended, Provider closed, and topic, region, credentials, index correct |
| Topic created but no application in the list | The topic is not an application; create the application via onboarding or `CreateAgentApplication` first, then use the returned Trace topic ID |
| Langfuse direct export returns 404 | Path is not `/v1/traces`; use Option 2's local proxy to rewrite the path and add `topic_id` |
| Need to report to both Langfuse and this product | Avoid multiple components overwriting the global Tracer; reuse `sdktrace.TracerProvider`, initialize Langfuse first, then `RegisterSpanProcessor` for a second exporter; manage shutdown uniformly |
| OTLP auth failure | Header should be `Authorization: Basic base64(SecretId + ":" + SecretKey)` and `topic_id: <TopicId>`; the example does not include an STS Token |
