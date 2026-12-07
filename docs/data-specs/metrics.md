# 指标口径与计算规则

> 定义请求数、会话数、Token、TTFT、耗时、错误、工具调用、成本等指标的统计口径与 SQL 写法。适合做数据分析、开发仪表盘、写查询的同学，也用于回答「控制台这个数是怎么算出来的」。

每条口径都配了可直接执行的语句，独立文件在 [`queries/`](../../queries/README.md)，需要哪条取哪条。

## 核心结论

1. **请求数、请求耗时、失败率都以 Root Span 为准**：Root = `parentSpanID` 为空的 Span。
2. **Token 只统计 `chat` Span，并按 `spanID` 去重**；agent Span 上的 usage 是聚合值，不能与 chat 相加。
3. **Trace 归属 Session 以 Root Span 的 `gen_ai.session.id` 为准**，避免并发场景下子 Span 串号。
4. **错误判定是「双轨」**：`statusCode = ERROR` 或 `finish_reasons` 含 `error/aborted`（`length` 视为截断）。
5. 时间单位：顶层 `duration` 为纳秒，attribute 里的 `*_ms` 为毫秒，不能混用。

## 1. Root Span

```sql
* | SELECT * WHERE "parentSpanID" = ''
```

- **Root 判定**：`parentSpanID` 为空串。
- **多个 Root**：同一 traceID 下出现多个空 parent 的 Span，一般是上报端 bug，按 `start` 最早者作为 Root。
- **空壳 Trace**：只有 entry/agent、没有 step/chat，按正常 Trace 计请求数，但 Token、模型调用为 0。

## 2. 请求与会话

### 2.1 请求

| 指标 | 口径 |
|---|---|
| 请求数 | Root Span 上的 `COUNT(DISTINCT traceID)` |
| 请求耗时 | Root `duration`（纳秒，展示 `/1e6` 转毫秒） |
| 请求失败 | Root `statusCode = ERROR` |
| 归属 | Root 的 `service.name` |

### 2.2 会话

1. 每条 Trace 只归属一个 Session：取 Root Span 的 `gen_ai.session.id`。
2. Root 无 session.id 时，取该 Trace 内出现次数最多的 session.id；仍为空则归入「(无会话)」。

```sql
* | SELECT CAST("attribute.gen_ai.session.id" AS varchar) AS session_id,
  COUNT(DISTINCT traceID) AS traces,
  MIN(start) AS first_start,
  MAX("end") AS last_end
WHERE "parentSpanID" = ''
GROUP BY session_id
ORDER BY last_end DESC
LIMIT 50
```

| 会话级指标 | 口径 |
|---|---|
| 轮次数 | 归属该会话的 Trace 数（或用 `gen_ai.turn.id` 去重） |
| 会话耗时 | 归属 Trace 中 Root 的 `max(end) - min(start)`，含用户思考间隔 |
| 会话 Token / 成本 | 归属 Trace 内 chat Span 的去重 Token 之和 |
| 会话错误数 | 归属 Trace 中 Root 为 ERROR 的条数 |

## 3. Token 统计与去重

### 3.1 统计范围

| 规则 | 说明 |
|---|---|
| 只算 chat Span | `gen_ai.span.kind='chat'`；Langfuse 为 `observation.type='generation'` |
| 排除 agent Span | agent 上的 `gen_ai.usage.*` 是本 turn 所有 chat 的聚合值 |
| 按 spanID 去重 | 同一 chat 可能有请求/响应两行，先按 spanID 取各 usage 字段 MAX，再求和 |

```sql
* | SELECT SUM(in_tok) AS in_tok, SUM(out_tok) AS out_tok,
  SUM(cr) AS cache_read, SUM(cw) AS cache_write, SUM(rs) AS reasoning
FROM (
  SELECT spanID,
    MAX(try(CAST("attribute.gen_ai.usage.input_tokens" AS bigint))) AS in_tok,
    MAX(try(CAST("attribute.gen_ai.usage.output_tokens" AS bigint))) AS out_tok,
    MAX(try(CAST("attribute.gen_ai.usage.cache_read.input_tokens" AS bigint))) AS cr,
    MAX(try(CAST("attribute.gen_ai.usage.cache_creation.input_tokens" AS bigint))) AS cw,
    MAX(try(CAST("attribute.gen_ai.usage.reasoning_output_tokens" AS bigint))) AS rs
  FROM log
  WHERE "attribute.gen_ai.span.kind" = 'chat'
  GROUP BY spanID
)
```

### 3.2 总 Token

```text
total = COALESCE(NULLIF(Σ total_tokens, 0),
                 max(0, Σin − Σcache_read − Σcache_write) + Σcache_read + Σcache_write + Σout + Σreasoning)
```

优先用上报的 `total_tokens`；全部缺失时回退为 input + output + reasoning。

## 4. 缓存 Token

| 字段 | 含义 |
|---|---|
| `gen_ai.usage.cache_read.input_tokens` | 命中提供商缓存的输入 Token |
| `gen_ai.usage.cache_creation.input_tokens` | 写入缓存的输入 Token |

- 本规范约定 `input_tokens` **已包含**缓存读写部分，上报端需把「input 不含缓存」的原始 usage 换算后再写入。
- 未命中输入 = `input_tokens − cache_read − cache_creation`，小于 0 时按 0 处理。
- 缓存命中率 = `Σcache_read / Σinput_tokens`（只在 chat Span 上算；分母为 0 时不展示）。

## 5. 首 Token 时延（TTFT）

| 项 | 口径 |
|---|---|
| 字段 | chat Span 的 `gen_ai.response.time_to_first_token_ms`（毫秒） |
| 统计 | 只统计字段存在且 > 0 的 chat；按模型取 AVG 与 P50/P90/P99 |
| 缺失 | 非流式调用和不支持的接入方式不产生 TTFT，按「不参与统计」处理，不能记 0 |

```sql
attribute.gen_ai.span.kind:"chat" | SELECT "attribute.gen_ai.request.model" AS model,
  AVG(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double))) AS avg_ttft_ms,
  APPROX_PERCENTILE(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)), 0.9) AS p90_ttft_ms
WHERE try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)) > 0
GROUP BY model
```

输出速率（每秒输出 Token）推荐口径：`output_tokens / ((chat_duration_ms − ttft_ms) / 1000)`；无 TTFT 时用 `output_tokens / (chat_duration_ms / 1000)`。

## 6. 耗时

| 指标 | 口径 |
|---|---|
| 请求耗时 | Root Span `duration/1e6`（ms） |
| 模型调用耗时 | chat Span `duration`；为 0 时回退 `gen_ai.chat.duration_ms` |
| 工具耗时 | tool Span `duration`；为 0 时回退 `gen_ai.tool.call.duration_ms` |
| ReAct 轮耗时 | step Span `duration` |

注意：「全部 Span 平均耗时」把 entry、chat、tool 混在一起，没有业务含义；请求耗时应只看 Root。

## 7. 错误判定

| 值 | 含义 |
|---|---|
| `ERROR` | 失败 |
| `2` | 历史数字状态，等同 ERROR |
| `OK` | 成功 |
| `UNSET` | 未设置，按成功处理（OTLP 通道成功时为 UNSET） |

检索统一写 `statusCode IN ('ERROR','2')`。

| 指标 | 口径 |
|---|---|
| 请求失败数 / 失败率 | Root 为 ERROR 的 Trace 数 / 请求数 |
| 含错误 Trace 占比 | 任一 Span 为 ERROR 的 Trace 数 / 请求数 |
| 错误 Span 数 | `COUNT(DISTINCT spanID)` where ERROR |
| 模型调用错误 | chat 为 ERROR，或 `finish_reasons` 含 `error` |
| 工具错误 | tool 为 ERROR，或存在 `gen_ai.tool.error.type` |

注意：页面「错误数」与「失败请求数」应区分命名，避免把 Span 级错误数与请求数相除得到超过 100% 的「错误率」。

## 8. 调用次数

| 指标 | 推荐口径 |
|---|---|
| 工具调用次数 | `COUNT(DISTINCT spanID)` where `span.kind='tool'` |
| 模型调用次数 | `COUNT(DISTINCT spanID)` where `span.kind='chat'` |
| Skill 调用次数 | tool Span 中 `tool.name` 为 Skill 且 arguments 有值 |
| MCP 工具 | `tool.name` 以 `mcp__` 开头，或 `tool.type='mcp'` |
| ReAct 轮次 | 每条 Trace 的 `MAX(gen_ai.react.round)`；轮次 > 10 可作为疑似死循环信号 |

## 9. 成本计算

按 chat Span 逐条计算后求和（单价单位：元/百万 Token）：

```text
cost = (input − cache_read − cache_creation) × 输入单价
     + cache_read × 缓存读单价
     + cache_creation × 缓存写单价
     + output × 输出单价
```

- 价格表按 `gen_ai.request.model` 匹配，未命中时尝试 `gen_ai.response.model`。
- 某模型无价格时记为「未配置」，不参与合计，并在页面提示。
- 没有价格字段时，只报告 Token，不推算金额。

## 10. 首次输入与最后输出

| 项 | 来源 | 提取规则 |
|---|---|---|
| 输入 | Root（entry）的 `gen_ai.input.messages` | 取 `parts[]` 中 `type='text'` 的 `content` 拼接，`role='user'` 的最后一条 |
| 输出 | Root（entry）的 `gen_ai.output.messages` | `role='assistant'` 的最后一条 |
| 无 entry | agent Span 的 input/output | — |

会话级：首次输入 = 归属该会话、Root `start` 最早的 Trace 的输入；最后输出 = Root `end` 最晚的 Trace 的输出。

## 11. 缺失字段处理

| 字段 | 缺失时处理 |
|---|---|
| `gen_ai.usage.*` | 求和按 0；求平均时排除该 Span；用 `try(CAST(...))` 防类型错误 |
| `total_tokens` | 回退 input + output |
| `cache_*` | 按 0；命中率分母为 0 时不展示 |
| `request.model` | 回退 `response.model`，仍缺失记 `unknown` |
| `time_to_first_token_ms` | 不参与 TTFT 统计，不记 0 |
| `duration = 0`（叶子） | 回退 `*_duration_ms`；仍无则不参与耗时统计 |
| `session.id` | 归入「(无会话)」，不合并 |
| `agent.name` | 回退 `gen_ai.agent.type`，再回退 `service.name` |

## 12. 指标速查

| 指标 | 范围 | 公式 |
|---|---|---|
| 请求数 | Root | `COUNT(DISTINCT traceID)` |
| 请求耗时 P50/P90/P99 | Root | `APPROX_PERCENTILE(duration/1e6, p)` |
| 请求失败率 | Root | ERROR Trace 数 / 请求数 |
| 会话数 | Root | `COUNT(DISTINCT CAST(session.id AS varchar))` |
| 模型调用次数 | chat | `COUNT(DISTINCT spanID)` |
| 输入/输出/总 Token | chat，spanID 去重 | 第 3 节 |
| 缓存命中率 | chat | `Σcache_read / Σinput` |
| TTFT | chat，字段 > 0 | AVG / 分位 |
| 工具调用次数 / 失败率 | tool | `COUNT(DISTINCT spanID)` / ERROR 占比 |
| ReAct 平均轮次 | step 或 chat | 每 Trace `MAX(react.round)` 的平均 |
| 成本 | chat | 第 9 节 |
