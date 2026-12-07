# 示例与数据样例

本目录提供两类内容：

- `traces/`：脱敏后的 Span 数据样例（解析后的语义结构），可直接用于理解字段结构、测试解析逻辑、校验集成产物。
- `python/`、`go/`、`java/`：可运行的接入示例代码。
- `agent-tools/`：本机编码 Agent（OpenCode、OpenClaw 等）的安装与验证命令。

## 接入示例

| 示例 | 说明 |
|---|---|
| `python/langchain` | LangChain/LangGraph SDK，覆盖工具调用与 ReAct 轮次 |
| `python/python-agent` | 无侵入探针（`agentobs-instrument`），覆盖 LangGraph Agent |
| `python/openai-agents` | OpenAI Agents SDK，覆盖工具调用 |
| `python/langfuse` | Langfuse 埋点 + OTLP 直传 |
| `python/openai-sdk` | 原生 OpenAI SDK + Python 探针（无侵入） |
| `python/agent-application` | Agent 应用管理 API 生命周期（创建/查询/修改/删除） |
| `python/agentscope` | AgentScope Python SDK 接入骨架 |
| `go/eino` | Eino SDK（ADK Agent），内置桩模型，离线可跑 |
| `go/trpc-agent-go` | trpc-agent-go OTLP/HTTP 直传辅助片段 |
| `java/spring-ai` | Spring AI SDK，Spring Boot 应用 |
| `java/agentscope` | AgentScope Java SDK 接入骨架 |
| `agent-tools` | OpenCode / OpenClaw 等本机 Agent 的安装与验证 |

## 数据样例说明

`traces/*.json` 是**解码后的语义结构**（`attribute` / `resource` 为对象）。原始日志中这两个字段是 JSON 字符串，读取时需先解码：

```sql
-- 原始日志中 attribute 是字符串
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model LIMIT 10
```

样例文件与 `schemas/trace-span.schema.json` 配套，可通过 `scripts/validate-samples.py` 校验一致性。

## 校验样例

```bash
pip install jsonschema
python scripts/validate-samples.py
```

## 避免重复上报

Python 探针和框架 SDK 不要同时启用。例如运行 `python/langchain` 时，不要再用 `agentobs-instrument` 启动；运行 `python/python-agent` 时，也不要额外调用框架 SDK 的 `setup()`。两条路径写入同一主题会造成重复 Trace。

## 推荐验证顺序

1. 先运行 `python/langchain`，验证 SDK 能上报完整 Agent、Step、Chat 与 Tool Span。
2. 运行 `python/python-agent`，验证 Python 探针在无侵入场景下同样能还原完整链路。
3. 运行 `python/openai-agents`，验证 OpenAI Agents SDK 的专用插件。
4. 运行 `python/langfuse`，验证已有 Langfuse 埋点通过 OTLP 直传。
5. 运行 `go/eino`，验证 Go 语言 Eino SDK 的 ADK 链路（内置桩模型，无需模型 Key）。
6. 运行 `python/openai-sdk`，验证原生 OpenAI SDK 通过 Python 探针采集。
7. 运行 `python/agent-application`，验证 Agent 应用管理 API。
8. 运行 `java/spring-ai`，验证 Spring AI SDK。
9. 最后用 `examples/traces/*.json` 对照 `schemas/trace-span.schema.json`，检查字段语义与机器可读契约。

## 数据样例清单

| 文件 | Span 类型 | 说明 |
|---|---|---|
| `entry-span.json` | ENTRY | 应用入口，Trace 根节点 |
| `agent-span.json` | AGENT | 一次 Agent 执行，含聚合 Token |
| `step-span.json` | STEP | 一次 ReAct 循环 |
| `chat-span.json` | CHAT | 一次模型调用（含工具调用意图） |
| `tool-span.json` | TOOL | 一次工具调用 |
