# Trace 与 Span 字段规范

> 说明 Agent Trace 数据的日志格式：顶层字段、resource/attribute 字段、各 Span 类型的必填/选填字段，以及与 OTel GenAI SemConv 的映射。适合编写检索分析语句、开发接入 SDK、做数据校验和产品设计的同学。

## 核心结论

1. **一条日志 = 一个 Span**。顶层是 OTLP 对齐字段（`traceID/spanID/parentSpanID/name/kind/start/end/duration/statusCode` 等），业务语义在 `attribute` 内，运行环境在 `resource` 内；`attribute`、`resource`、`links`、`logs` 在原始日志中都是 JSON 字符串。
2. **per-turn Trace 模型**：用户每次交互（turn）生成一条独立 Trace，同一会话的多条 Trace 通过 `gen_ai.session.id` 关联；ID 形成 `session → turn（{sessionId}:t{N}）→ step（{turnId}:s{N}）` 的前缀链。
3. Span 类型由 `attribute.gen_ai.span.kind` 区分，共 9 种：`entry / session / agent / step / chat / tool / chain / retriever / rerank`，前 6 种为核心类型，后 3 种为 LangChain/RAG 可选类型。
4. 所有 Span 必填 4 个 attribute：`gen_ai.span.kind`、`gen_ai.operation.name`、`gen_ai.session.id`、`gen_ai.turn.id`；chat 与 tool 另有类型专属必填字段。
5. 字段命名以 OTel GenAI SemConv 为基底；与 Langfuse 字段体系（`langfuse.*`）不同，同一主题的分析语句必须先判定接入方式。

## 1. 数据模型

### 1.1 物理结构

```text
顶层字段（OTLP 对齐）
  traceID / spanID / parentSpanID / name / kind / start / end / duration
  statusCode / statusMessage / links / logs / traceState
resource（JSON 字符串）：service.name、host.name、deployment.environment.name ...
attribute（JSON 字符串）：gen_ai.span.kind、gen_ai.session.id、gen_ai.turn.id、gen_ai.request.model ...
```

- OTLP 中 Resource 是一批 Span 共享的；服务端在 OTLP 转换时把它序列化到每条 Span 的 `resource` 字段。
- 控制台对 `attribute` 开启 JSON 子字段索引后，可直接用 `"attribute.gen_ai.request.model"` 检索和聚合；未建索引的子字段用 `json_extract_scalar(attribute,'$."gen_ai.request.model"')` 读取。

### 1.2 per-turn Trace 与 ID 链

| ID | 格式 | 示例 | 说明 |
|---|---|---|---|
| `gen_ai.session.id` | 宿主生成的 UUID/随机串 | `sess_a8f2e91b` | 跨 Trace 关联键 |
| `gen_ai.turn.id` | `{sessionId}:t{N}` | `sess_a8f2e91b:t1` | N 从 1 递增 |
| `gen_ai.step.id` | `{turnId}:s{N}` | `sess_a8f2e91b:t1:s2` | N 从 1 递增 |
| `traceID` | 32 位 hex | `4bf92f3577b34da6a3ce929d0e0e4736` | per-turn 唯一 |
| `spanID` | 16 位 hex | `00f067aa0ba902b7` | Span 唯一 |

### 1.3 Span 类型总表

| gen_ai.span.kind | 含义 | gen_ai.operation.name | OTLP kind | name 格式 | 父级 |
|---|---|---|---|---|---|
| `entry` | 应用入口，turn 根 | `enter_application` | server | `enter_application` | 无 |
| `session` | 会话 wrapper | `session` | internal | `session` | 无 |
| `agent` | Agent 执行本次 turn | `invoke_agent` / `invoke_subagent` | internal | `invoke_agent {agentName}` | entry / session / tool |
| `step` | ReAct 单轮 | `react` | internal | `react round_{N}` | agent |
| `chat` | LLM 调用 | `chat` | client | `chat {model}` | step / chain |
| `tool` | 工具调用 | `execute_tool` | client | `execute_tool {toolName}` | step / chain |
| `chain` | 编排管道节点 | `chain` | internal | `chain {runnableName}` | agent / step / chain |
| `retriever` | 文档检索 | `retrieval` | internal | `retrieval {retrieverName}` | step / chain |
| `rerank` | 文档重排 | `rerank_documents` | internal | `rerank_documents {model}` | step / chain / retriever |

## 2. 顶层字段

| 字段 | 类型 | 必填 | 说明 | 校验规则 |
|---|---|---|---|---|
| `traceID` | string | 是 | Trace ID | `^[0-9a-f]{32}$` |
| `spanID` | string | 是 | Span ID | `^[0-9a-f]{16}$` |
| `parentSpanID` | string | 否 | 父 Span ID；根 Span 为空串 | 空串或 16 位 hex |
| `name` | string | 是 | 人类可读名，格式见 1.3 | 非空 |
| `kind` | string | 是 | `internal` / `client` / `server` | 小写 |
| `start` | string | 是 | 开始时间，Unix 纳秒 | 16–19 位数字 |
| `end` | string | 是 | 结束时间，Unix 纳秒 | ≥ start |
| `duration` | string | 否 | 持续时间，纳秒 | 非负整数字符串 |
| `statusCode` | string | 是 | `OK` / `ERROR` / `UNSET` | 历史自定义 Exporter 曾写数字 `2` 表示错误 |
| `statusMessage` | string | 否 | 错误文本 | ERROR 时应有值，实际常为空 |
| `links` | string | 否 | JSON 数组字符串，默认 `"[]"` | 合法 JSON |
| `logs` | string | 否 | Span Events JSON 数组字符串，默认 `"[]"` | 合法 JSON |
| `traceState` | string | 否 | W3C TraceState，默认空串 | — |
| `resource` | string | 是 | Resource JSON 字符串，必含 `service.name` | 合法 JSON |
| `attribute` | string | 是 | Span 属性 JSON 字符串，必含 `gen_ai.span.kind` | 合法 JSON |

时间与单位：

- 顶层 `start/end/duration` 一律为**纳秒**；展示毫秒用 `duration/1000000`。
- attribute 中的 `*_ms`（`gen_ai.chat.duration_ms`、`gen_ai.tool.call.duration_ms`、`gen_ai.response.time_to_first_token_ms`）为**毫秒**，不能与顶层混用。
- 叶子 Span 若宿主只给出完成事件，会用 `*_duration_ms` 回填 `start = end - duration`；无法回填时 `end = start`、`duration = "0"`，此时 0 表示「未知」而非「瞬时」。

## 3. resource 字段

同一 Trace 内所有 Span 共享 resource。

| 字段 | 必填 | 说明 | 示例 |
|---|---|---|---|
| `service.name` | 是 | 服务名 | `codebuddy`、`deepseek-harness` |
| `service.version` | 否 | 业务服务版本 | `1.0.7` |
| `service.instance.id` | 否 | 服务实例 ID | `codebuddy@<host>:<pid>` |
| `host.name` / `host.ip` | 否（推荐） | 主机名 / IP | `<hostname>` |
| `process.pid` / `process.runtime.name` / `process.runtime.version` | 否 | 进程与运行时 | `python` / `3.11.0` |
| `telemetry.sdk.name` / `.language` / `.version` | 否 | 上报 SDK 信息 | `tencentcloud-cls-sdk-langchain` |
| `deployment.environment.name` | 否（推荐） | 部署环境 | `prod` |
| `cloud.provider` / `cloud.region` | 否 | 云厂商 / 地域 | `tencent_cloud` / `ap-guangzhou` |
| `os.type` / `os.version` | 否 | 操作系统 | `linux` |

注意：

- `service.name`、`host.name` 属于 resource，不应写进 attribute；用户、会话、模型等业务字段在 attribute。
- 部分 SDK 把自身版本写入 `service.version`，规范语义应为业务版本。

## 4. attribute 公共字段

| 字段 | 必填 | 适用 | 说明 |
|---|---|---|---|
| `gen_ai.span.kind` | 是 | 全部 | 见 1.3 |
| `gen_ai.operation.name` | 是 | 全部 | 必须与 span.kind 一一对应 |
| `gen_ai.session.id` | 是 | 全部 | 会话 ID，非空 |
| `gen_ai.turn.id` | 是 | 全部 | 以 session.id 为前缀 + `:t` + 正整数 |
| `gen_ai.step.id` | step/chat/tool 必填 | 见左 | 以 turn.id 为前缀 + `:s` + 正整数 |
| `gen_ai.user.id` | 否 | 全部 | 用户 ID |
| `gen_ai.user.name` | 否 | 全部 | 用户名 |
| `gen_ai.agent.type` | agent 必填 | agent | `codebuddy`、`workbuddy`、`claude-code`、`deepseek-harness`、`eino`、`spring-ai` 等 |
| `gen_ai.system` | 否 | chat 等 | 模型厂商：`anthropic`/`openai`/`deepseek`/`tencent` 等 |
| `gen_ai.provider.name` | 否 | chat 等 | 实际服务商，常见 `anthropic`、`unknown` |

## 5. 各 Span 类型字段

公共必填（第 4 节）不再重复。

### 5.1 entry

| 字段 | 必填 | 说明 |
|---|---|---|
| `gen_ai.entry.type` | 否 | `cli` / `ide` / `gateway` / `api` |
| `gen_ai.entry.platform` | 否 | `terminal` / `vscode` / `jetbrains` |
| `gen_ai.input.messages` | 否 | 本 turn 用户原始输入 |
| `gen_ai.output.messages` | 否 | Agent 最终答复 |

entry 的 input/output 是「首次输入/最后输出」的数据源。

### 5.2 agent

| 字段 | 必填 | 说明 |
|---|---|---|
| `gen_ai.agent.type` | 是 | Agent 类型 |
| `gen_ai.agent.name` | 是 | `main` 或子 Agent 名 |
| `gen_ai.agent.id` | 否 | Agent 实例 ID |
| `gen_ai.agent.message_count` | 否 | 本 turn LLM 调用次数（聚合） |
| `gen_ai.agent.tool_call_count` | 否 | 本 turn 工具调用次数（聚合） |
| `gen_ai.usage.input_tokens` / `output_tokens` / `total_tokens` | 否 | 子 chat 的 Σ 聚合值 |
| `gen_ai.usage.cache_read.input_tokens` / `cache_creation.input_tokens` | 否 | 子 chat 的 Σ 聚合值 |
| `gen_ai.usage.reasoning_output_tokens` | 否 | 子 chat 的 Σ 聚合值 |
| `gen_ai.agent.scope` | 否 | 子 Agent 固定为 `subagent` |
| `gen_ai.subagent.parent_tool_call.id` | 否 | 触发子 Agent 的父 `gen_ai.tool.call.id` |
| `gen_ai.input.messages` / `gen_ai.output.messages` | 否 | 首条用户输入 / 最终答复 |

子 Agent 挂在父 turn 的 tool Span 下，`operation.name=invoke_subagent`、`gen_ai.agent.scope=subagent`。agent Span 上的 Token 是聚合值，与 chat Span 相加会重复计数。

### 5.3 step

| 字段 | 必填 | 说明 |
|---|---|---|
| `gen_ai.step.id` | 是 | `{turnId}:s{round}` |
| `gen_ai.react.round` | 是 | 轮次，从 1 开始 |
| `gen_ai.react.finish_reason` | 是 | `tool_calls` / `stop` / `error` / `max_rounds` |
| `gen_ai.react.thought` | 否 | 本轮思考文本 |
| `gen_ai.react.observation` | 否 | 本轮观察结果 |

### 5.4 chat

| 字段 | 必填 | 说明 |
|---|---|---|
| `gen_ai.step.id` | 是 | 所属 step |
| `gen_ai.request.model` | 是 | 请求模型名 |
| `gen_ai.response.finish_reasons` | 是 | 数组，元素：`stop` / `tool_calls` / `end_turn` / `length` / `cancelled` / `content_filter` / `error` |
| `gen_ai.usage.input_tokens` | 是 | 输入 Token（≥0），含缓存读写部分 |
| `gen_ai.usage.output_tokens` | 是 | 输出 Token（≥0） |
| `gen_ai.input.messages` 或 `gen_ai.input.messages_delta` | 是（二选一） | 完整输入或增量输入 |
| `gen_ai.output.messages` | 是 | 输出消息 |
| `gen_ai.response.model` / `gen_ai.response.id` | 否 | 实际响应模型 / 响应 ID |
| `gen_ai.response.time_to_first_token_ms` | 否 | 首 Token 时延（ms） |
| `gen_ai.usage.total_tokens` | 否 | 总 Token |
| `gen_ai.usage.cache_read.input_tokens` / `cache_creation.input_tokens` | 否 | 缓存命中 / 写入 Token |
| `gen_ai.usage.reasoning_output_tokens` | 否 | 推理输出 Token |
| `gen_ai.chat.duration_ms` | 否 | LLM 调用耗时（ms） |
| `gen_ai.request.temperature` / `top_p` / `max_tokens` | 否 | 模型请求参数 |

### 5.5 tool

| 字段 | 必填 | 说明 |
|---|---|---|
| `gen_ai.step.id` | 是 | 所属 step |
| `gen_ai.tool.name` | 是 | 工具名；MCP 工具常带 `mcp__{server}__` 前缀 |
| `gen_ai.tool.type` | 是 | `function` / `mcp` / `retrieval` |
| `gen_ai.tool.call.id` | 是 | 调用 ID，与 LLM 返回的 tool_call_id 对应 |
| `gen_ai.tool.call.arguments` | 是 | 入参 JSON |
| `gen_ai.tool.call.result` | 是 | 返回值 |
| `gen_ai.tool.call.exec.id` | 否 | 同一调用多次执行的区分 ID |
| `gen_ai.tool.call.duration_ms` | 否 | 工具执行耗时（ms） |
| `gen_ai.tool.error.type` / `gen_ai.tool.error.message` | 否 | 工具级错误分类 / 消息 |
| `error.type` | 否 | OTel 错误类型（ERROR 时） |

`gen_ai.tool.error.type` 建议取值：`timeout`、`permission_denied`、`not_found`、`connection_error`、`validation_error`、`auth_error`、`rate_limit`、`execution_error`、`system_error`、`tool_error`。命令行工具可按 exit code 快速归类：124→timeout、126→permission_denied、127→not_found。

### 5.6 chain / retriever / rerank（可选）

| Span | 字段 | 必填 | 说明 |
|---|---|---|---|
| chain | `gen_ai.chain.name` | 否 | Runnable/Chain 名 |
| chain | `gen_ai.chain.input` / `.output` | 否 | 需开启内容采集 |
| retriever | `gen_ai.retrieval.query_text` | 是 | 检索查询文本 |
| retriever | `gen_ai.retrieval.documents.count` / `.duration_ms` | 否 | 文档数 / 耗时 |
| rerank | `gen_ai.provider.name` / `gen_ai.request.model` | 否（推荐） | cohere / jina / flashrank 等 |
| rerank | `gen_ai.rerank.query_text` / `gen_ai.request.top_k` | 否 | 查询 / top_k |
| rerank | `gen_ai.rerank.input_documents.count` / `output_documents.count` | 否 | 输入 / 输出文档数 |

## 6. 消息格式

`gen_ai.input.messages` / `gen_ai.output.messages` 为数组：

```json
[
  {
    "role": "assistant",
    "parts": [
      {"type": "text", "content": "已完成重构"},
      {"type": "reasoning", "content": "..."},
      {"type": "tool_call", "id": "call_001", "name": "read_file", "arguments": {"path": "a.py"}}
    ],
    "finish_reason": "tool_call"
  }
]
```

- `role`：`user` / `assistant` / `system` / `tool`；`finish_reason` 仅 assistant 有。
- `gen_ai.input.messages_delta`：增量输入，与完整输入二选一，用于减小体积。

## 7. 内容采集开关

| 通道 | 开关 | 默认 |
|---|---|---|
| OTel 通用 | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` | 视 SDK |
| LangChain SDK | 同上，取值 `full` / `truncate` / `off` | SDK 原生 `full`；接入 Skill 默认 `truncate` |
| chain input/output | `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental` | 不采集 |
| retriever / rerank 文档 | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true` | 不采集 |

消息、工具参数与结果可能包含源码、命令、路径和业务数据，生产接入前需确认采集范围与脱敏策略。

## 8. 检索写法

```sql
-- 已建 JSON 子字段索引
attribute.gen_ai.span.kind:"chat" | SELECT "attribute.gen_ai.request.model" AS model, COUNT(*) AS cnt GROUP BY model

-- 未建索引，用 json_extract_scalar
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model, AVG(duration)/1000000 AS avg_ms GROUP BY model
```

## 9. 跨接入方式差异

不同接入通道在 `kind` 大小写、成功状态值（`OK` / `UNSET`）、是否有顶层 `sessionID` 等方面存在差异，检索时应做兼容写法，例如状态统一写 `statusCode IN ('ERROR','2')`。Langfuse 通道的业务属性以 `langfuse.*` 前缀为主，分析前先抽样确认实际属性名。

## 10. 数据样例与 Schema

本规范配套提供：

- JSON Schema：[`schemas/trace-span.schema.json`](../../schemas/trace-span.schema.json)（字段规范的机器可读契约，可配合校验器使用）。
- 数据样例：[`examples/traces/`](../../examples/traces/)（脱敏后的 entry/agent/step/chat/tool Span 样例，解析后的语义结构；`full-trace.json` 是一条完整链路）。

在仓库根目录校验样例：

```bash
pip install jsonschema
python scripts/validate-samples.py
```

> 注意：Schema 校验的是解码后的 `attribute` / `resource` 对象；原始日志中这两者是 JSON 字符串，校验前需先解码。
