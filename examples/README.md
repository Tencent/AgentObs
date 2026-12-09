# 示例与数据样例

[English](README.en.md) | 简体中文

本目录提供两类内容：

- `traces/`：脱敏后的 Span 数据样例（单 Span 与完整链路），可直接用于理解字段结构、测试解析逻辑、校验集成产物。
- `python/`、`go/`、`java/`：接入示例代码，可运行性见下表。
- `agent-tools/`：本机编码 Agent（OpenCode、OpenClaw 等）的安装与验证命令。

## 接入示例

`状态` 一列决定 AI 能否直接把代码当模板复制：

- **可运行**：依赖齐全，填凭证即可跑出数据。
- **骨架**：只演示初始化与埋点位置，业务构造需按实际框架版本补全。
- **片段**：需粘贴进已有工程，不能单独编译。

| 示例 | 状态 | 说明 | 跑完应看到 |
|---|---|---|---|
| `python/langchain` | 可运行 | LangChain/LangGraph SDK，覆盖工具调用与 ReAct 轮次 | entry + agent + step + chat + tool |
| `python/python-agent` | 可运行 | 无侵入探针（`agentobs-instrument`），覆盖 LangGraph Agent | entry + agent + step + chat + tool |
| `python/openai-agents` | 可运行 | OpenAI Agents SDK，覆盖工具调用 | entry + agent + chat + tool |
| `python/langfuse` | 可运行 | Langfuse 埋点 + OTLP 直传 | entry + agent + chat |
| `python/openai-sdk` | 可运行 | 原生 OpenAI SDK + Python 探针（无侵入），需 OpenAI 兼容模型 | entry + chat |
| `python/agent-application` | 可运行 | `get_credentials.py` 一键准备接入凭证（地域、Trace 主题 ID、API Key）；`main.py` 演示应用生命周期 | 输出可 `export` 的变量；或控制台出现并删除一个应用 |
| `python/agentscope` | 骨架 | AgentScope Python SDK 接入位置 | 补全 Agent 构造后才有数据 |
| `go/eino` | 可运行 | Eino SDK（ADK Agent），内置桩模型，离线可跑 | entry + agent + step + chat |
| `go/trpc-agent-go` | 片段 | trpc-agent-go OTLP/HTTP 直传辅助代码 | 粘贴进工程后才有数据 |
| `java/spring-ai` | 可运行 | Spring AI SDK，Spring Boot 应用 | entry + chat |
| `java/agentscope` | 骨架 | AgentScope Java SDK 接入位置 | 补全 model/toolkit 后才有数据 |
| `agent-tools` | 命令片段 | OpenCode / OpenClaw 等本机 Agent 的安装与验证 | 本机 Agent 产生真实会话 |

跑完任一样例后，把导出的 Span 交给校验器确认结构：

```bash
python scripts/validate-trace.py trace-export.json
```

没有真实数据时，可先用 [`traces/full-trace.json`](traces/full-trace.json) 验证工具链：

```bash
python scripts/validate-trace.py examples/traces/full-trace.json
```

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
| `full-trace.json` | ENTRY / AGENT / STEP / CHAT / TOOL | 一条完整链路，可直接用 `validate-trace.py` 校验 |

## 相关文档

- 字段规范：[`docs/data-specs/trace-span-spec.md`](../docs/data-specs/trace-span-spec.md)
- 查询模板：[`queries/README.md`](../queries/README.md)
- 接入指南：[`docs/integrations/`](../docs/integrations/)
- 英文索引：[`README.en.md`](README.en.md)
