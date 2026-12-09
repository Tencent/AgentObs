# AgentScope SDK integration

> AgentScope provides Python and Java SDKs. Python calls `init()` once for automatic instrumentation; Java calls `ClsObservability.install()` and mounts a tracing middleware on the agent.

## Key takeaways

1. Python supports AgentScope v1 / v2 with the same `init()`; Java supports AgentScope Java 2.x.
2. Python calls `init()` before creating agents, models, and tools; Java mounts `obs.newTracingMiddleware()` when building `ReActAgent`.
3. Java's `install()` throws `IllegalStateException` and lists missing required parameters.
4. Python provides the `cls_config verify` command for connectivity self-check.

## Python integration

```bash
pip install tencentcloud-agentobs-sdk-agentscope
```

```python
import asyncio
from tencentcloud_agentobs_sdk_agentscope import init

init()

agent = Agent(
    name="assistant",
    system_prompt="...",
    model=model,
    toolkit=toolkit,
)
reply = asyncio.run(agent.reply(
    UserMsg(name="user", content="What is the weather in Beijing?"),
))
```

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>          # recommended; or CLS_SECRET_ID / CLS_SECRET_KEY
```

```bash
python -m tencentcloud_agentobs_sdk_agentscope.cls_config verify
```

## Java integration

```xml
<dependency>
    <groupId>com.tencentcloudapi.observability</groupId>
    <artifactId>tencentcloud-agentobs-sdk-agentscope-java</artifactId>
    <version>0.0.6</version>
</dependency>
```

```java
import com.tencentcloudapi.observability.agentscope.ClsObservability;
import io.agentscope.core.ReActAgent;
import io.agentscope.core.agent.RuntimeContext;
import io.agentscope.core.message.Msg;
import io.agentscope.core.middleware.MiddlewareBase;

ClsObservability obs = ClsObservability.install();

ReActAgent agent = ReActAgent.builder()
        .name("assistant")
        .sysPrompt("You are a helpful assistant.")
        .model(model)
        .toolkit(toolkit)
        .middleware((MiddlewareBase) obs.newTracingMiddleware())
        .build();

RuntimeContext ctx = RuntimeContext.builder()
        .sessionId("session-1234")
        .userId("user-5678")
        .build();

Msg reply = agent.call("What is the weather in Beijing?", ctx).block();
```

`RuntimeContext`'s `sessionId` / `userId` write `gen_ai.session.id` / `gen_ai.user.id` respectively. Call `obs.flush()` and `obs.shutdown()` before short tasks exit.

## Configuration

| Method | SDK | Description |
|---|---|---|
| Environment variables | Python, Java | General approach |
| `.env` file | Java | Working directory `./.env` or `~/.agentobs-agentscope/config.env` |
| `ClsConfig.builder()` | Java | Explicit parameters |

Java priority: `ClsConfig.builder()` > environment variables > `.env`.

| Environment variable | Builder | Default | Description |
|---|---|---|---|
| `CLS_SERVICE_NAME` | `.serviceName(String)` | `agentscope-app` | Service name |
| `CLS_SOURCE` | `.source(String)` | local IP | Source identifier |
| `CLS_BATCH_SIZE` | `.batchSize(Integer)` | `32` | Spans per batch, 1–1000 |
| `CLS_DEBUG` | `.debug(Boolean)` | `false` | Verbose logging |

## FAQ

| Symptom | Fix |
|---|---|
| No local spans | Confirm SDK installed, Python `init()` runs before creating agents, Java middleware mounted, and the request actually triggered calls |
| Connectivity verification fails | Check endpoint has no scheme/path, region matches, topic ID correct, credentials valid and authorized, network reachable |
| Missing tokens or model attributes | From the model client response; cannot capture if the model does not return them |
| Missing input/output or tool arguments | Check whether content capture is disabled |
| Duplicate traces | Check whether official tracing or other OpenTelemetry instrumentation is enabled simultaneously |
| Java agent call tree broken | Upgrade to 0.0.4+; 0.0.3 and earlier conflict with `-javaagent` |
