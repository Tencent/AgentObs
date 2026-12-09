# AgentScope SDK 接入

> AgentScope 提供 Python 和 Java 两套 SDK。Python 调用一次 `init()` 自动插桩；Java 调用 `ClsObservability.install()` 并为 Agent 挂载 Tracing 中间件。

## 核心结论

1. Python 支持 AgentScope v1 / v2，同一 `init()` 接入；Java 支持 AgentScope Java 2.x。
2. Python 在创建 Agent、模型、工具前调用 `init()`；Java 在构建 `ReActAgent` 时挂载 `obs.newTracingMiddleware()`。
3. Java 必填参数缺失时 `install()` 抛 `IllegalStateException` 并列出缺失项。
4. Python 可用 `cls_config verify` 命令做连通性自检。

## Python 接入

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
    UserMsg(name="user", content="北京天气怎么样？"),
))
```

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>          # 推荐；也可改用 CLS_SECRET_ID / CLS_SECRET_KEY
```

```bash
python -m tencentcloud_agentobs_sdk_agentscope.cls_config verify
```

## Java 接入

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

Msg reply = agent.call("北京天气怎么样？", ctx).block();
```

`RuntimeContext` 的 `sessionId` / `userId` 分别写入 `gen_ai.session.id` / `gen_ai.user.id`。短任务退出前调用 `obs.flush()`、`obs.shutdown()`。

## 配置方式

| 配置方式 | 适用 SDK | 说明 |
|---|---|---|
| 环境变量 | Python、Java | 通用方式 |
| `.env` 文件 | Java | 工作目录 `./.env` 或 `~/.agentobs-agentscope/config.env` |
| `ClsConfig.builder()` | Java | 显式指定参数 |

Java 优先级：`ClsConfig.builder()` > 环境变量 > `.env`。

| 环境变量 | Builder | 默认 | 说明 |
|---|---|---|---|
| `CLS_SERVICE_NAME` | `.serviceName(String)` | `agentscope-app` | 服务名 |
| `CLS_SOURCE` | `.source(String)` | 本机 IP | 来源标识 |
| `CLS_BATCH_SIZE` | `.batchSize(Integer)` | `32` | 每批 Span 数，1–1000 |
| `CLS_DEBUG` | `.debug(Boolean)` | `false` | 详细日志 |

## 常见问题

| 现象 | 处理 |
|---|---|
| 本地无 Span | 确认 SDK 已装、Python `init()` 在创建 Agent 前执行、Java 已挂载中间件、请求确实触发调用 |
| 连通性验证失败 | 检查 Endpoint 无协议/路径、地域一致、主题 ID 正确、凭证有效且有权、网络可达 |
| 缺 Token 或模型属性 | 来自模型客户端返回；模型未返回时无法采集 |
| 缺输入输出或工具参数 | 检查是否关闭内容采集 |
| 重复 Trace | 检查是否同时启用官方 Tracing 或其他 OpenTelemetry 插桩 |
| Java Agent 调用树断裂 | 升级到 0.0.4+；0.0.3 及更早版本与 `-javaagent` 冲突 |
