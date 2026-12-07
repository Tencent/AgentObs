# 查询分析与 SQL 实践

> 汇总在「检索分析」中查询 Agent Trace 数据的常用语法、SQL 模板与已知坑。适合数据分析、控制台开发与排障的同学。

本文的语句都有对应的独立文件，按「问题 → 文件」组织在 [`queries/`](../../queries/README.md)，可跳过正文直接取用。

## 核心结论

1. 检索语法沿用：`key:value`、大写 `AND/OR/NOT`、`>` `<` 比较、`[a TO b]` 区间、`*` 通配、`"短语"`；分析用 `|` 管道接 SQL。
2. 业务语义在 `attribute`（JSON 字符串）内；已建 JSON 子字段索引用 `"attribute.gen_ai.span.kind"`，未建索引用 `json_extract_scalar`。
3. 状态统一写 `statusCode IN ('ERROR','2')`；Token 只统计 chat Span 并按 spanID 去重。
4. JSON 子字段做 `IN` 子查询时结果可能不稳定，两侧及子查询的 `GROUP BY/ORDER BY` 加 `CAST(... AS varchar)`。
5. 字段口径以接入方式区分：AgentObs 通道用 `gen_ai.*`，Langfuse 通道用 `langfuse.*`，先抽样确认再写查询。

## 1. 检索语法

```text
# KV 检索
statusCode:ERROR
attribute.gen_ai.span.kind:"chat"
gen_ai.request.model:gpt-4o

# 组合
status:ERROR duration:>5000 model:gpt-4o

# 短语 / 通配
name:"invoke_agent *"
gen_ai.tool.name:mcp__*
```

## 2. 常用查询模板

### 2.1 请求与 Trace

```sql
-- 最新 Trace 概览
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10

-- 根 Span 数量（请求数）
* | SELECT COUNT(DISTINCT traceID) AS requests WHERE "parentSpanID" = ''

-- 错误请求
* | SELECT traceID, statusCode, statusMessage WHERE "parentSpanID" = '' AND statusCode IN ('ERROR','2')
```

### 2.2 会话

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

### 2.3 Token

```sql
-- 按模型统计 Token（chat 去重）
* | SELECT "attribute.gen_ai.request.model" AS model,
  SUM(COALESCE("attribute.gen_ai.usage.total_tokens",
      COALESCE("attribute.gen_ai.usage.input_tokens",0) + COALESCE("attribute.gen_ai.usage.output_tokens",0))) AS total_tokens
WHERE "attribute.gen_ai.span.kind" = 'chat'
GROUP BY model
ORDER BY total_tokens DESC
```

### 2.4 成本

```sql
-- 成本 = (输入-缓存读)×输入单价 + 缓存读×缓存读单价 + 输出×输出单价
* | SELECT "attribute.gen_ai.request.model" AS model,
  SUM((COALESCE("attribute.gen_ai.usage.input_tokens",0)
       - COALESCE("attribute.gen_ai.usage.cache_read.input_tokens",0)
       - COALESCE("attribute.gen_ai.usage.cache_creation.input_tokens",0)) / 1000000.0 * 0.014
    + COALESCE("attribute.gen_ai.usage.cache_read.input_tokens",0) / 1000000.0 * 0.014
    + COALESCE("attribute.gen_ai.usage.output_tokens",0) / 1000000.0 * 0.06) AS cost
WHERE "attribute.gen_ai.span.kind" = 'chat'
GROUP BY model
```

### 2.5 错误

```sql
-- 按类型统计错误 Span
* | SELECT name, kind, COUNT(*) AS cnt WHERE statusCode IN ('ERROR','2') GROUP BY name, kind ORDER BY cnt DESC LIMIT 20

-- 模型调用错误（隐性异常）
* | SELECT "attribute.gen_ai.request.model" AS model, COUNT(*) AS cnt
WHERE "attribute.gen_ai.response.finish_reasons" LIKE '%error%'
   OR "attribute.gen_ai.response.finish_reasons" LIKE '%aborted%'
GROUP BY model
```

### 2.6 TTFT

```sql
attribute.gen_ai.span.kind:"chat" | SELECT "attribute.gen_ai.request.model" AS model,
  AVG(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double))) AS avg_ttft_ms,
  APPROX_PERCENTILE(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)), 0.9) AS p90_ttft_ms
WHERE try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)) > 0
GROUP BY model
```

### 2.7 工具调用

```sql
-- 工具调用次数与失败率
* | SELECT "attribute.gen_ai.tool.name" AS tool, COUNT(*) AS calls,
  COUNT_IF(statusCode IN ('ERROR','2')) AS errors
WHERE "attribute.gen_ai.span.kind" = 'tool'
GROUP BY tool
ORDER BY calls DESC LIMIT 20
```

### 2.8 ReAct 轮次（死循环识别）

```sql
* | SELECT traceID, MAX(try(CAST("attribute.gen_ai.react.round" AS bigint))) AS rounds
WHERE "attribute.gen_ai.react.round" IS NOT NULL
GROUP BY traceID
HAVING rounds > 10
ORDER BY rounds DESC LIMIT 50
```

## 3. 字段方言

| 语义 | AgentObs 通道 | Langfuse 通道 |
|---|---|---|
| 会话 | `attribute.gen_ai.session.id` | `attribute.langfuse.session.id`（缺失回退 `session.id`） |
| 用户 | `attribute.gen_ai.user.id` | `attribute.langfuse.user.id` / `user.id` |
| 模型 | `attribute.gen_ai.request.model` | `attribute.langfuse.observation.model.name` |
| Token | `attribute.gen_ai.usage.input_tokens` | `attribute.gen_ai.usage.input_tokens` 或 Langfuse usage |
| 类型 | `attribute.gen_ai.span.kind` | `attribute.langfuse.observation.type` |

## 4. 已知坑

| 坑 | 现象 | 处理 |
|---|---|---|
| JSON 子字段 IN 子查询 | 同一 SQL 随机返回 0 或 N 行 | `IN` 两侧及子查询 `GROUP BY/ORDER BY` 加 `CAST(... AS varchar)` |
| `json_extract_scalar` 返回 null | 已建 JSON 子字段索引后取原始 JSON 失败 | 改用双引号点号语法 `"attribute.gen_ai.request.model"` |
| Token 统计为 0 | 只 `json_extract` 且 `total_tokens` 填充率低 | 用双引号点号 + `input+output` 兜底 |
| 状态值不统一 | 有的写 `ERROR`，历史写 `2`，成功写 `UNSET` | 统一 `statusCode IN ('ERROR','2')` |
| TTFT 检索报 not indexed | 字段默认未建索引 | 用 SQL `LIKE` 或拉原始日志 |
