# 框架 SDK 接入

> 框架 SDK 接入总览，覆盖 AgentScope（Python/Java）、OpenAI Agents SDK、LangChain/LangGraph、Spring AI、Eino。Python 场景优先用无侵入探针，其余框架按需使用对应 SDK。

## 核心结论

1. 框架 SDK 统一写入 `entry → agent → step → chat / tool` 的 Trace 结构。
2. 鉴权只支持 SecretId/SecretKey（不支持匿名写入）；Java SDK 缺少凭证时应用会启动失败。
3. 地域/内网变量：大多数 SDK 用 `CLS_ENDPOINT`，Eino 用 `CLS_DEFAULT_REGION` + `TENCENTCLOUD_SECRET_ID/KEY`。
4. 短生命周期进程退出前必须调用 `shutdown()` / `flush()`。
5. Python 应用若同时支持探针与 SDK，优先使用 Python 探针；各框架完整接入、配置与排障见下方独立文档。

## 1. 总览

| SDK | 适用框架 | 当前版本 | 安装 | 凭证变量 | 地域变量 |
|---|---|---|---|---|---|
| AgentScope Python | AgentScope v1/v2 | 0.1.6 | `pip install tencentcloud-agentobs-sdk-agentscope` | `CLS_API_KEY` 或 `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| AgentScope Java | AgentScope Java 2.x | 0.0.6 | Maven/Gradle | `CLS_API_KEY` 或 `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| OpenAI Agents SDK | OpenAI Agents SDK（Python） | 0.0.3 | `pip install tencentcloud-agentobs-sdk-openai-agent` | `CLS_API_KEY` 或 `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| LangChain / LangGraph | LangChain、LangGraph、Deep Agents | 0.0.4 | `pip install tencentcloud-agentobs-sdk-langchain` | `CLS_API_KEY` 或 `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| Spring AI | Spring AI 1.0.x/2.0.x | 1.0.2 | Maven/Gradle | `CLS_API_KEY` 或 `CLS_SECRET_ID/KEY` | `CLS_ENDPOINT` |
| Eino | CloudWeGo Eino v0.9.x（Go） | v0.1.1 | `go get` + Handler | `CLS_API_KEY` 或 `TENCENTCLOUD_SECRET_ID/KEY` | `CLS_DEFAULT_REGION` |

设置 `CLS_API_KEY` 后，所有 SDK 都忽略 SecretId/SecretKey。

## 2. LangChain / LangGraph

完整配置、内容采集与排障见 [`langchain-sdk.md`](langchain-sdk.md)。

```bash
pip install tencentcloud-agentobs-sdk-langchain
```

```python
import os
os.environ["CLS_SECRET_ID"] = "<SecretId>"
os.environ["CLS_SECRET_KEY"] = "<SecretKey>"
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

from tencentcloud_agentobs_sdk_langchain import setup
setup()

# 正常使用 LangChain / LangGraph
```

- 内容采集：`OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` 取值 `full` / `truncate` / `off`。
- 退出前调用 SDK 的 `shutdown()`。

## 3. OpenAI Agents SDK

完整配置与子 Agent 排障见 [`openai-agents-sdk.md`](openai-agents-sdk.md)。

```bash
pip install tencentcloud-agentobs-sdk-openai-agent
```

```python
import os
os.environ["CLS_SECRET_ID"] = "<SecretId>"
os.environ["CLS_SECRET_KEY"] = "<SecretKey>"
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

from tencentcloud_agentobs_sdk_openai_agent import setup
setup()
```

> 注意：不要调用 `set_tracing_disabled(True)`，否则 Span 依赖的 trace processor 会被关闭，上报 0 span。

## 4. AgentScope

Python / Java 两套 SDK 的完整配置见 [`agentscope-sdk.md`](agentscope-sdk.md)。

### 4.1 Python

```bash
pip install tencentcloud-agentobs-sdk-agentscope
```

```python
import os
os.environ["CLS_SECRET_ID"] = "<SecretId>"
os.environ["CLS_SECRET_KEY"] = "<SecretKey>"
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

import agentscope
from tencentcloud_agentobs_sdk_agentscope import init
init()
```

> AgentScope 1.x 需补装 `tqdm`，并建议使用 `mcp<2`。

### 4.2 Java

引入 Maven/Gradle 依赖后，在应用初始化时：

```java
ClsObservability.install();
```

再注册对应的 middleware。Java SDK 缺少 SecretId/SecretKey 时 `install()` 会抛 `IllegalStateException`，应用无法启动。

## 5. Spring AI

完整注册、采样与流式调用见 [`spring-ai-sdk.md`](spring-ai-sdk.md)。

引入 Maven/Gradle 依赖后，注册 `ObservationRegistry`：

```java
// 注册 ObservationHandler 到 ObservationRegistry
```

需要 JDK 17+。Spring AI 调模型 404 时，检查 base URL 是否多带了 `/v1`（框架会自行拼接 `/v1/chat/completions`）。

## 6. Eino（Go）

```bash
go get github.com/TencentCloud/tencentcloud-agentobs-sdk-eino-go
```

```go
import (
    "os"
    // eino handler
)

os.Setenv("CLS_DEFAULT_REGION", "ap-guangzhou")
os.Setenv("CLS_TOPIC_ID", "<TopicId>")
os.Setenv("TENCENTCLOUD_SECRET_ID", "<SecretId>")
os.Setenv("TENCENTCLOUD_SECRET_KEY", "<SecretKey>")
```

注册 Handler 后使用。内网接入在代码 `Config` 中设 `Intranet: true`；TTFT 需要 `EnableStreaming: true`。

完整的 ADK / Graph / Chain / Workflow 注册方式、会话关联、采样与常见问题见 [`eino-sdk.md`](eino-sdk.md)。

## 7. 验证

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

## 8. 常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 上报 0 span（OpenAI Agents） | 关闭了 tracing | 不要调用 `set_tracing_disabled(True)` |
| Java 应用启动异常 | 缺凭证 | 配置 SecretId/SecretKey |
| Eino 返回 region/credentials required | 变量名错误 | 改用 `CLS_DEFAULT_REGION`、`TENCENTCLOUD_SECRET_ID/KEY` |
| Spring AI 调模型 404 | base URL 带 `/v1` | 去掉 `/v1` |
| 脚本结束最后一批丢失 | 未 flush | 退出前调用 `shutdown()`/`flush()` |
