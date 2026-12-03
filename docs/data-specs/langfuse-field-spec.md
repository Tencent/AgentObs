# Langfuse SDK Trace 字段规范

> 定义通过 Langfuse SDK + OpenTelemetry 上报的 Trace 字段，供 Langfuse 类型应用的检索分析、自定义仪表盘和排障使用。Agent 类型应用的字段见 `trace-span-spec.md`。

## 核心结论

1. Langfuse 类型应用保留 Langfuse 原生语义，不做归一化。
2. 每条日志对应一个 OTel Span；顶层字段在根层级，服务环境在 `resource`，业务语义在 `attribute`。
3. `attribute`、`resource` 在原始记录中是 JSON 编码字符串，检索需带 `attribute.` / `resource.` 前缀。
4. 会话、用户推荐用 `attribute.session.id` / `attribute.user.id`；`attribute.langfuse.*` 为兼容旧版命名的映射字段。
5. `attribute.user.id` 是 text 类型；纯数字用户 ID 仍应按文本检索。

## 数据模型

```json
{
  "traceID": "<32 位十六进制 Trace ID>",
  "spanID": "<16 位十六进制 Span ID>",
  "parentSpanID": "<父 Span ID>",
  "name": "<Span 名称>",
  "kind": "CLIENT",
  "start": "<Unix 纳秒时间戳>",
  "end": "<Unix 纳秒时间戳>",
  "duration": "<纳秒>",
  "statusCode": "OK",
  "resource": {
    "service.name": "<服务名称>",
    "telemetry.sdk.language": "python"
  },
  "attribute": {
    "langfuse.trace.name": "<Trace 名称>",
    "langfuse.environment": "production",
    "session.id": "<会话 ID>",
    "user.id": "<用户 ID>",
    "langfuse.observation.type": "generation",
    "langfuse.observation.model.name": "<模型名称>",
    "langfuse.observation.usage_details": {
      "input": 1000,
      "output": 200,
      "total": 1200
    }
  }
}
```

## Trace 顶层字段

以下字段为 OpenTelemetry Span 标准结构，位于日志根层级。

| 字段名 | 类型 | 说明 |
|---|---|---|
| traceID | text | Trace 唯一标识，关联同一请求链路的多个 Span |
| spanID | text | 当前 Span 唯一标识 |
| parentSpanID | text | 父 Span 标识；根 Span 通常为空 |
| name | text | Span 名称，通常等价于操作名 |
| kind | text | INTERNAL / CLIENT / SERVER / PRODUCER / CONSUMER |
| start / end | long | 起止时间，纳秒 |
| duration | long | 持续时间，纳秒，通常为 end - start |
| statusCode | text | OK / ERROR / UNSET |
| statusMessage | text | 异常时的状态信息 |
| links / logs | text | Span 链接 / Span Events |
| host | text | 上报主机 |
| service | text | 上报服务名称 |
| otlp.name / otlp.version | text | Exporter 或 SDK 名称 / 版本 |

## Resource 字段

Resource 由 OpenTelemetry SDK 自动注入，检索需加 `resource.` 前缀。

| 字段名 | 类型 | 说明 |
|---|---|---|
| resource.service.name | text | 服务名称 |
| resource.service.version | text | 服务版本 |
| resource.deployment.environment | text | 部署环境，如 dev / test / prod |
| resource.host.arch / host.id | text | 主机架构 / 主机标识 |
| resource.telemetry.sdk.language | text | SDK 语言，如 python / nodejs |
| resource.telemetry.sdk.name / version | text | SDK 名称 / 版本 |
| resource.process.pid | long | 进程 PID |
| resource.process.command / command_args | text | 进程启动命令 / 参数 |
| resource.process.executable.name / path | text | 可执行文件名 / 路径 |
| resource.process.owner | text | 进程归属用户 |
| resource.process.runtime.name / version / description | text | 运行时名称 / 版本 / 描述 |

## Trace 级字段

记录在根 Span 上的会话级信息，检索需加 `attribute.` 前缀。

| 字段名 | 类型 | 说明 |
|---|---|---|
| attribute.langfuse.trace.name | text | Trace 名称 |
| attribute.langfuse.trace.input / output | text | 根 Span 输入 / 最终结果 |
| attribute.langfuse.trace.tags | text | 标签数组 |
| attribute.langfuse.trace.public | text | 公开标记 |
| attribute.langfuse.trace.metadata | json | Trace 元数据，可透传业务自定义键值 |
| attribute.langfuse.environment | text | Langfuse 环境，对应 OTel deployment.environment |
| attribute.langfuse.release | text | 应用版本或 Release 标识 |
| attribute.langfuse.version | text | Langfuse SDK 版本 |
| attribute.langfuse.internal.is_app_root / as_root | text | 根 Span 标记 |

后备字段名（未上报主字段时读取）：

| 字段名 | 说明 |
|---|---|
| attribute.langfuse.public | `langfuse.trace.public` 的后备 |
| attribute.langfuse.tags | `langfuse.trace.tags` 的后备 |
| attribute.langfuse.metadata | `langfuse.trace.metadata` / `langfuse.observation.metadata` 的通用后备 |

## 会话与用户字段

| 字段名 | 类型 | 说明 |
|---|---|---|
| attribute.session.id | text | 会话 ID，推荐字段 |
| attribute.user.id | text | 用户 ID，推荐字段 |
| attribute.langfuse.session.id | text | 兼容旧版命名的会话 ID 映射 |
| attribute.langfuse.user.id | text | 兼容旧版命名的用户 ID 映射 |

`attribute.user.id` 为 text 类型，即使值是纯数字也不要按数值类型检索，否则非纯数字的用户 ID 会检索失败。

## Observation 级字段

一个 Observation 对应一个子 Span，类型为 generation、span 或 event。

| 字段名 | 类型 | 说明 |
|---|---|---|
| attribute.langfuse.observation.type | text | generation / span / event |
| attribute.langfuse.observation.input | json | 入参，可含消息列表和工具描述 |
| attribute.langfuse.observation.output | text | 模型输出或操作结果 |
| attribute.langfuse.observation.level | text | DEBUG / DEFAULT / WARNING / ERROR |
| attribute.langfuse.observation.status_message | text | 状态信息，与顶层 statusMessage 对齐 |
| attribute.langfuse.observation.model.name | text | 模型名，generation 类型必填 |
| attribute.langfuse.observation.model.parameters | text | temperature、top_p、max_tokens 等 |
| attribute.langfuse.observation.usage_details | json | Token 用量对象 |
| attribute.langfuse.observation.usage_details.input / output / total | long | 输入 / 输出 / 总 Token |
| attribute.langfuse.observation.cost_details | text | 成本详情，按 input / output / total 分项 |
| attribute.langfuse.observation.completion_start_time | text | 首 Token 返回时间，用于计算 TTFT |
| attribute.langfuse.observation.metadata | json | Observation 元数据，可透传业务自定义键值 |

## LLM 消息字段

`attribute.langfuse.observation.input` 的子字段：

| 字段名 | 类型 | 说明 |
|---|---|---|
| attribute.langfuse.observation.input.messages | text | LLM 消息数组，OpenAI messages 格式 |
| attribute.langfuse.observation.input.tools | text | 可用工具描述 |
| attribute.langfuse.observation.input.toolCalls | text | 工具调用结果 |

## metadata 集成约定字段

以下为 OpenAI、LangChain、Vercel AI SDK 等集成框架写入 metadata 的固定键。未上报会话与用户字段时，可从这些字段提取后备值：

| 字段名 | 用途 |
|---|---|
| attribute.langfuse.trace.metadata.langfuse_user_id | 用户 ID 后备 |
| attribute.langfuse.trace.metadata.langfuse_session_id | 会话 ID 后备 |
| attribute.langfuse.trace.metadata.langfuse_tags | 标签后备 |
| attribute.langfuse.observation.metadata.langfuse_user_id | Observation 级用户 ID 后备 |
| attribute.langfuse.observation.metadata.langfuse_session_id | Observation 级会话 ID 后备 |
| attribute.langfuse.observation.metadata.langfuse_tags | Observation 级标签后备 |

## 业务自定义字段

可通过 Langfuse SDK 的 `metadata` 参数透传业务自定义键值，落入 `attribute.langfuse.trace.metadata` 或 `attribute.langfuse.observation.metadata`，按完整路径检索。

自定义字段不得覆盖标准字段，且不应上报密码、密钥、Token 或个人信息。

## 暂不支持

以下字段当前不参与索引与 SQL 分析，仅支持全文检索：

- `attribute.langfuse.observation.prompt.name`：对应 Langfuse Prompt 管理能力。
- `attribute.langfuse.experiment.*`：对应 Langfuse Evaluation 与 Experiment 能力。

## 检索示例

查询 ERROR 等级 Observation：

```
"attribute.langfuse.observation.level":"ERROR"
```

按模型统计 Token 用量：

```sql
* | SELECT "attribute.langfuse.observation.model.name" AS model,
         SUM("attribute.langfuse.observation.usage_details.total") AS total_tokens,
         SUM("attribute.langfuse.observation.usage_details.input") AS input_tokens,
         SUM("attribute.langfuse.observation.usage_details.output") AS output_tokens,
         COUNT(*) AS calls
  GROUP BY model
  ORDER BY total_tokens DESC
  LIMIT 10
```

按用户统计调用次数：

```sql
* | SELECT "attribute.user.id" AS uid, COUNT(*) AS cnt
  GROUP BY uid
  ORDER BY cnt DESC
```

查询单条 Trace 完整调用链：

```sql
traceID:"<Trace ID>"
  | SELECT spanID, parentSpanID, name,
           "attribute.langfuse.observation.type" AS obs_type,
           duration
    ORDER BY start ASC
```

