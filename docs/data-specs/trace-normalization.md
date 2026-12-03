# Trace 归一化

> 不同框架和生态使用不同的字段名表达同一类信息。Agent 可观测在写入时自动归一化，把常见 Trace 语义统一到一套字段，供控制台展示、检索和统计使用。

## 核心结论

1. 归一化只对接入类型为 Agent 的应用生效；Langfuse 类型应用保留原生数据格式。
2. 支持 OpenTelemetry GenAI、Langfuse、LangSmith、OpenInference、OpenLLMetry 等上报来源。
3. 同一应用可以同时使用多种上报来源，各自独立识别，互不影响。
4. 归一化不丢弃数据、不截断内容、不改变调用链父子关系和耗时。
5. 部分原字段会统一为规范字段名；继续使用旧字段名可能查不到结果。

## 归一化范围

| 信息 | 控制台体现 |
|---|---|
| 调用类型 | 调用链节点按入口、Agent、模型调用、工具调用、检索等类型展示和筛选 |
| 输入输出 | 调用详情展示每一步输入和输出 |
| Token 用量 | 调用详情展示，并汇总到应用 Token 统计 |
| 模型 | 模型调用节点展示所使用的模型 |
| 会话与用户 | 同一会话的多轮调用关联查看，可按用户检索 |

## 字段转换示例

### 调用类型

以下示例把一次工具调用统一为 `gen_ai.span.kind=tool`：

| 上报格式 | 上报写法 | 归一化写法 |
|---|---|---|
| OpenTelemetry GenAI | `gen_ai.operation.name=execute_tool` | `gen_ai.span.kind=tool` |
| Langfuse | `langfuse.observation.type=tool` | `gen_ai.span.kind=tool` |
| LangSmith | `langsmith.span.kind=tool` | `gen_ai.span.kind=tool` |
| OpenInference | `openinference.span.kind=TOOL` | `gen_ai.span.kind=tool` |
| OpenLLMetry | `traceloop.span.kind=tool` | `gen_ai.span.kind=tool` |

模型调用、Agent、检索等其他类型按同样方式统一。例如 `openinference.span.kind=LLM` 和 `langfuse.observation.type=generation` 都统一为 `gen_ai.span.kind=chat`。

### 关键语义字段

| 信息 | 上报写法示例 | 归一化写法 |
|---|---|---|
| 模型 | `llm.model_name`、`langfuse.observation.model.name` | `gen_ai.request.model` |
| 输入 | `input.value`、`langfuse.observation.input` | `gen_ai.input.messages` |
| 输出 | `output.value`、`langfuse.observation.output` | `gen_ai.output.messages` |
| 输入 Token | `llm.token_count.prompt`、Langfuse usage details 中的 `input` | `gen_ai.usage.input_tokens` |
| 输出 Token | `llm.token_count.completion`、Langfuse usage details 中的 `output` | `gen_ai.usage.output_tokens` |
| 会话 | `session.id` | `gen_ai.session.id` |

### 完整示例

以 OpenInference 上报的一次模型调用为例：

```json
{
  "openinference.span.kind": "LLM",
  "llm.model_name": "deepseek-v3",
  "input.value": "[{\"role\": \"user\", \"content\": \"订单 ORD-70007 能换成大容量的吗？\"}]",
  "output.value": "{\"role\": \"assistant\", \"content\": \"可以换货，需补差价 40 元。\"}",
  "llm.token_count.prompt": 1423,
  "llm.token_count.completion": 286,
  "session.id": "session-001"
}
```

归一化后：

```json
{
  "gen_ai.span.kind": "chat",
  "gen_ai.request.model": "deepseek-v3",
  "gen_ai.input.messages": "[{\"role\": \"user\", \"content\": \"订单 ORD-70007 能换成大容量的吗？\"}]",
  "gen_ai.output.messages": "[{\"role\": \"assistant\", \"content\": \"可以换货，需补差价 40 元。\"}]",
  "gen_ai.usage.input_tokens": 1423,
  "gen_ai.usage.output_tokens": 286,
  "gen_ai.session.id": "session-001"
}
```

## 常见问题

| 问题 | 说明 |
|---|---|
| 归一化会改变原始数据吗 | 只统一字段写法；不丢弃数据，不截断内容，不改写调用链 |
| 为什么有的调用没有类型 | 上报数据没有调用类型字段，或该类型暂不在支持范围；数据仍会完整写入 |
| 为什么按原字段名搜不到 | 归一化后部分字段已统一为规范名称；改用规范字段检索 |
| 需要什么配置 | Agent 类型应用写入时自动归一化，无需额外配置 |
| 为什么 Langfuse 应用没有归一化 | Langfuse 类型应用保留原生字段；如需归一化，请上报到 Agent 类型应用 |

