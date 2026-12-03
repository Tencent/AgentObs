# Spring AI SDK 接入

> 在 Spring AI 应用引入 `tencentcloud-agentobs-sdk-springai-java`，注册到 Spring AI 使用的 `ObservationRegistry`，即可自动采集 `ChatClient`、`ChatModel`、`@Tool`、Embedding 和向量检索。

## 核心结论

1. 支持 JDK 17+、Spring AI 1.0.x / 2.0.x、Spring Boot 3.x / 4.x。
2. SDK 必须注册到 Spring AI 实际使用的同一个 `ObservationRegistry`。
3. 必填配置缺失时初始化抛 `IllegalStateException` 并列出缺失项。
4. 采样以单轮对话（一次顶层 `ChatClient` 调用）为单位，默认全量。

## 依赖

```xml
<dependency>
    <groupId>com.tencentcloudapi.observability</groupId>
    <artifactId>tencentcloud-agentobs-sdk-springai-java</artifactId>
    <version>1.0.1</version>
</dependency>
```

## 配置

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_SECRET_ID=<SecretId>
export CLS_SECRET_KEY=<SecretKey>
```

也可写入 `./.env` 或 `~/.agentobs-springai/config.env`：

```bash
CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
CLS_TOPIC_ID=<TopicId>
CLS_SECRET_ID=<SecretId>
CLS_SECRET_KEY=<SecretKey>
```

## 初始化

Spring Boot 应用声明 Bean：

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

非 Spring Boot 应用：

```java
ClsObservability obs = ClsObservability.install();
obs.registerOn(registry);
// ... 原有 Spring AI 业务代码 ...
obs.flush();
obs.shutdown();
```

显式传配置：

```java
ClsObservability obs = ClsObservability.install(
        ClsConfig.builder()
                .serviceName("order-assistant")
                .serviceVersion("2.3.0")
                .deploymentEnvironment("prod")
                .customAttribute("project_id", "proj_001")
                .build());
```

| Builder 方法 | 环境变量 | 默认 | 说明 |
|---|---|---|---|
| `serviceName` | `CLS_SERVICE_NAME` | `springai-app` | 服务名 |
| `serviceVersion` | `CLS_SERVICE_VERSION` | 无 | 服务版本 |
| `serviceInstanceId` | `CLS_SERVICE_INSTANCE_ID` | `<host>@<pid>` | 实例 ID |
| `deploymentEnvironment` | `CLS_DEPLOYMENT_ENVIRONMENT` | 无 | 部署环境 |
| `source` | `CLS_SOURCE` | 本机 IP | 上报来源 |
| `batchSize` | `CLS_BATCH_SIZE` | `32` | 每批 Span 数 |
| `sampleRatio` | `CLS_SAMPLE_RATIO` | `1.0` | 采样率 |
| `debug` | `CLS_DEBUG` | `false` | DEBUG 日志 |
| `reactorContextPropagation` | `CLS_SPRINGAI_REACTOR_CONTEXT_PROPAGATION` | `true` | 自动 Reactor 上下文传播 |
| `customAttribute(k,v)` | `CLS_CUSTOM_<KEY>` | 无 | 以 `agent.custom.<key>` 写入 |

## 会话与用户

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

## 调用树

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

## 采样与流式调用

- 采样率 `0.0–1.0`，`0.1` 约每 10 轮保留 1 轮；同一轮内所有 Span 要么全留要么全丢。
- 采样按轮次而非会话；需要完整会话审计时保持 `1.0`。
- `ChatClient.stream()` 会自动开启 Reactor 上下文传播；应用已自行开启时可关闭 SDK 的自动开启。

## 常见问题

| 现象 | 处理 |
|---|---|
| 启动报配置不完整 | 检查四项必填配置，报错会列出缺失项 |
| 控制台无 Trace | 确认 `registerOn()` 传的是 Spring AI 实际使用的 Registry；查看启动日志 `installed(...)`；检查地域、主题、凭证、网络，等待刷新周期 |
| 只有部分对话 | 检查 `sampleRatio`，全量设为 `1.0` |
| 流式被拆成多条 Trace | 确认 Reactor 上下文传播为 `true` |
| 会话 ID 显示 `sess-xxx` | 调用 `ClsBaggage.set(...)` 传入业务会话和用户 |
| 原生 `gen_ai.prompt` 为空 | Spring AI `include-prompt` 默认关闭；SDK 读对话内容写入 `gen_ai.input/output.messages` |
| 缺 Token 或模型属性 | 来自模型服务返回；未返回时无法采集 |
| 与 APM javaagent 冲突 | 不冲突；SDK 依赖已重定位到独立包名，不注册全局实例 |
