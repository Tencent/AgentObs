# Eino SDK integration

> Eino is CloudWeGo's open-source Go AI application framework. Add the SDK and register a callback handler to automatically capture ADK Runner and Graph / Chain / Workflow callback data, reported via OTLP/HTTP.

## Key takeaways

1. Go 1.23+, CloudWeGo Eino v0.9.x.
2. Create a Handler via `NewHandler`, then register it to ADK, Graph / Chain / Workflow, or global callbacks.
3. With ADK, you must consume the event iterator fully for the Agent Span to end.
4. Call `Shutdown` before process exit, with enough timeout for streaming callbacks.
5. The built-in exporter uses OTLP/HTTP (protobuf, gzip); API Key uses the `x-cls-apikey` header and SecretId/SecretKey uses HTTP Basic, both with a `topic_id` request header.

## Install and import

```bash
go get github.com/TencentCloud/tencentcloud-agentobs-sdk-eino-go
```

```go
import agentobs "github.com/TencentCloud/tencentcloud-agentobs-sdk-eino-go"
```

## Environment variables

```bash
export CLS_API_KEY=<ApiKey>            # recommended; or use SecretId/SecretKey below
# export TENCENTCLOUD_SECRET_ID=<SecretId>
# export TENCENTCLOUD_SECRET_KEY=<SecretKey>
export CLS_DEFAULT_REGION=ap-guangzhou
export CLS_TOPIC_ID=<TopicId>
```

| Item | Env var | Required | Description |
|---|---|---|---|
| Region | `CLS_DEFAULT_REGION` | Required when no custom Endpoint | Region, e.g. `ap-guangzhou` |
| TopicID | `CLS_TOPIC_ID` | yes | Trace log topic ID, not application ID |
| APIKey | `CLS_API_KEY` | one of two | Recommended, `x-cls-apikey` auth; takes precedence over SecretID/SecretKey |
| SecretID / SecretKey | `TENCENTCLOUD_SECRET_ID` / `TENCENTCLOUD_SECRET_KEY` | one of two | HTTP Basic auth |
| Endpoint | none | no | Custom reporting address; appends `/v1/traces` when no path |
| Intranet | none | no | `true` to use the private-network domain |
| CrossRegion | none | no | Target region for cross-region reporting |
| ServiceName | none | no | `service.name`, default `eino-agent` |
| Environment | none | no | `deployment.environment.name` |
| Release | none | no | `service.version` |
| SampleRate | none | no | Trace-ID sampling, `[0,1]`, default `1` |
| DisableContentCapture | none | no | `true` to not capture message content, tool args, and retrieval documents |

By default, the public address `https://{region}.cls.tencentcs.com/v1/traces` is built from the region; with `Intranet: true`, the private domain `{region}.cls.tencentyun.com` is used.

## Initialize the Handler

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

## Registration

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

### Global registration

```go
callbacks.AppendGlobalHandlers(handler)
```

After global registration, `WithCallbacks` is no longer needed per call; still call `handler.Shutdown` before exit.

## Session and user

| Option | Description |
|---|---|
| WithSessionID | Sets `gen_ai.session.id`; defaults to the Trace ID when unset |
| WithTurnID | Sets `gen_ai.turn.id` directly; overrides WithTurnIndex |
| WithTurnIndex | When WithTurnID is unset and index > 0, generates `{sessionID}:t{index}` |
| WithUserID / WithUserName | Sets user ID and user name |
| WithEntryType | Entry type, e.g. `api` / `cli` / `im`, default `sdk` |
| WithInput / WithInputMessages | Writes entry Span input; defaults to the first observed user message |
| WithAttributes | Adds custom string attributes to all Spans of the Trace |
| WithTraceID | Sets a 32-hex-char Trace ID; only applies when the SDK builds its own TracerProvider |

`EndTrace(ctx, output)` writes the final answer and ends the entry Span. When `output` is empty, it prefers the outermost agent output, then the last model output; repeat calls are safe, keeping the first non-empty output.

## Sampling, content, and errors

- `SampleRate` samples by Trace ID; `NewHandler` errors when out of `[0,1]`; both `0` and `1` keep all traces.
- `DisableContentCapture=true` does not capture message content, tool args, and retrieval documents, but still keeps tokens, latency, and IDs.
- `MaskFunc` can mask before export; masking runs before length truncation.
- `MaxAttributeValueLength` defaults to 256 KiB, `MaxSpanAttributeBytes` to 1,000,000 bytes; negative means unlimited.
- Failed chat/tool marked ERROR; a failed chat also marks its step ERROR.
- `context.Canceled` is recorded as `eino.status=cancelled`, interrupt/resume as `interrupted`, neither sets ERROR.
- ADK's `WillRetryError` is recorded only in `eino.retry.events`, not counted as failure.

## Verification

1. Run one request containing model and tool calls.
2. Consume the ADK event iterator fully, then call `EndTrace` after the request.
3. Call `Shutdown` or `Flush` before exit; export is async-batch, wait at least one refresh cycle.
4. In "Traces", check parent-child relations and latency of agent, model, and tool Spans.

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

Runnable example: [`examples/go/eino`](../../../examples/go/eino) (built-in stub model, no external model service).

## FAQ

| Symptom | Fix |
|---|---|
| `NewHandler` returns topic ID / credentials / region required | Provide `CLS_TOPIC_ID` and `CLS_API_KEY` (or `TENCENTCLOUD_SECRET_ID/KEY`); provide `CLS_DEFAULT_REGION` when no custom Endpoint |
| No Trace in console | Confirm Handler registered, region matches, topic is a log topic not an app ID, credentials have write permission, network reachable, event iterator consumed, `EndTrace` called, `Shutdown`/`Flush` called |
| Only some conversations have traces | Check `SampleRate` in `(0,1)`; observe `sampled_out_spans` or `queue_full_spans` |
| Missing input/output or tool args | Check `DisableContentCapture` and `MaskFunc` |
| Missing model name / temperature | Whether the model reports `model.CallbackInput`; Eino's auto-injected callbacks usually only carry messages |
| Agent Span never ends | ADK must consume the event iterator fully, including streaming messages |
| `http endpoint requires Config.Insecure` | When `Endpoint` uses `http://`, set `Insecure: true`; local debugging only |
| Log shows `processor_stopped_spans` | Some Spans ended after `Shutdown`; finish requests before Shutdown and allow enough timeout |
