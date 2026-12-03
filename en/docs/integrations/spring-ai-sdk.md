# Spring AI SDK integration

> Add `tencentcloud-agentobs-sdk-springai-java` to a Spring AI app, register it on the `ObservationRegistry` Spring AI uses, and `ChatClient`, `ChatModel`, `@Tool`, Embedding, and vector retrieval are captured automatically.

## Key takeaways

1. Supports JDK 17+, Spring AI 1.0.x / 2.0.x, Spring Boot 3.x / 4.x.
2. The SDK must register on the same `ObservationRegistry` Spring AI actually uses.
3. When required config is missing, initialization throws `IllegalStateException` listing missing items.
4. Sampling is per conversation turn (one top-level `ChatClient` call), default full.

## Dependency

```xml
<dependency>
    <groupId>com.tencentcloudapi.observability</groupId>
    <artifactId>tencentcloud-agentobs-sdk-springai-java</artifactId>
    <version>1.0.1</version>
</dependency>
```

## Configuration

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_SECRET_ID=<SecretId>
export CLS_SECRET_KEY=<SecretKey>
```

Or write to `./.env` or `~/.agentobs-springai/config.env`:

```bash
CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
CLS_TOPIC_ID=<TopicId>
CLS_SECRET_ID=<SecretId>
CLS_SECRET_KEY=<SecretKey>
```

## Initialize

Spring Boot app declares a Bean:

```java
import com.tencentcloudapi.observability.springai.ClsObservability;
import io.micrometer.observation.ObservationRegistry;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class ClsObservabilityConfig {

    @Bean(destroyMethod = "shutdown")
    public ClsObservability clsObservability(ObservationRegistry observationRegistry) {
        ClsObservability obs = ClsObservability.install();
        obs.registerOn(observationRegistry);
        return obs;
    }
}
```

Non-Spring-Boot app:

```java
ClsObservability obs = ClsObservability.install();
obs.registerOn(registry);
// ... existing Spring AI business code ...
obs.flush();
obs.shutdown();
```

Explicit config:

```java
ClsObservability obs = ClsObservability.install(
        ClsConfig.builder()
                .serviceName("order-assistant")
                .serviceVersion("2.3.0")
                .deploymentEnvironment("prod")
                .customAttribute("project_id", "proj_001")
                .build());
```

| Builder method | Env var | Default | Description |
|---|---|---|---|
| `serviceName` | `CLS_SERVICE_NAME` | `springai-app` | Service name |
| `serviceVersion` | `CLS_SERVICE_VERSION` | none | Service version |
| `serviceInstanceId` | `CLS_SERVICE_INSTANCE_ID` | `<host>@<pid>` | Instance ID |
| `deploymentEnvironment` | `CLS_DEPLOYMENT_ENVIRONMENT` | none | Deployment environment |
| `source` | `CLS_SOURCE` | local IP | Report source |
| `batchSize` | `CLS_BATCH_SIZE` | `32` | Spans per batch |
| `sampleRatio` | `CLS_SAMPLE_RATIO` | `1.0` | Sampling ratio |
| `debug` | `CLS_DEBUG` | `false` | DEBUG logs |
| `reactorContextPropagation` | `CLS_SPRINGAI_REACTOR_CONTEXT_PROPAGATION` | `true` | Auto Reactor context propagation |
| `customAttribute(k,v)` | `CLS_CUSTOM_<KEY>` | none | Written as `agent.custom.<key>` |

## Session and user

```java
import com.tencentcloudapi.observability.springai.ClsBaggage;

@PostMapping("/chat")
public String chat(@RequestHeader("X-Session-Id") String sessionId,
                   @RequestHeader("X-User-Id") String userId,
                   @RequestBody String prompt) {
    ClsBaggage.set(sessionId, userId);
    try {
        return chatClient.prompt().user(prompt).call().content();
    } finally {
        ClsBaggage.clear();
    }
}
```

## Call tree

```text
enter_application
└─ invoke_agent main
   ├─ react round_1
   │  ├─ chat <model>
   │  ├─ execute_tool <tool>
   │  │  └─ invoke_subagent <tool>
   │  │     └─ react round_1 ─ chat / execute_tool ...
   │  ├─ embedding
   │  └─ retrieval <store>
   └─ react round_2 .. N
      └─ chat <model> / execute_tool <tool> ...
```

## Sampling and streaming

- Sampling ratio `0.0–1.0`; `0.1` keeps about 1 in 10 turns; all Spans in a turn are kept or dropped together.
- Sampling is per turn, not per session; keep `1.0` for full session audit.
- `ChatClient.stream()` auto-enables Reactor context propagation; disable the SDK's auto-enable if the app already enables it.

## FAQ

| Symptom | Fix |
|---|---|
| Startup reports incomplete config | Check the four required config items; the error lists missing ones |
| No Trace in console | Confirm `registerOn()` passes the Registry Spring AI uses; check startup log `installed(...)`; check region, topic, credentials, network; wait one refresh cycle |
| Only some conversations | Check `sampleRatio`; set `1.0` for full |
| Streaming split into multiple traces | Confirm Reactor context propagation is `true` |
| Session ID shows `sess-xxx` | Call `ClsBaggage.set(...)` with business session and user |
| Native `gen_ai.prompt` empty | Spring AI `include-prompt` is off by default; SDK reads conversation content into `gen_ai.input/output.messages` |
| Missing tokens or model attributes | From the model service response; cannot capture if not returned |
| Conflict with APM javaagent | No conflict; SDK dependencies are relocated to an independent package name and do not register a global instance |
