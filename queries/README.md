# SQL 模板

> 可直接粘贴到控制台「检索分析」执行的分析语句。每个文件只回答一个问题，文件头的注释写明用途、口径与依赖字段。

[English](README.en.md) | 简体中文

## 问题 → 文件

| 我想知道 | 文件 |
|---|---|
| 数据有没有进来 | [`01-latest-traces.sql`](01-latest-traces.sql) |
| 这段时间有多少请求 | [`02-request-count.sql`](02-request-count.sql) |
| 哪些请求失败了 | [`03-error-requests.sql`](03-error-requests.sql) |
| 把 Root Span 原文取出来 | [`04-root-spans.sql`](04-root-spans.sql) |
| 有哪些会话、各自持续多久 | [`05-session-list.sql`](05-session-list.sql) |
| Token 总量怎么拆 | [`06-token-breakdown.sql`](06-token-breakdown.sql) |
| 哪个模型最费 Token | [`07-tokens-by-model.sql`](07-tokens-by-model.sql) |
| 花了多少钱 | [`08-cost-by-model.sql`](08-cost-by-model.sql) |
| 首 Token 时延多少 | [`09-ttft-by-model.sql`](09-ttft-by-model.sql) |
| 哪一步在报错 | [`10-errors-by-span.sql`](10-errors-by-span.sql) |
| 有没有「看着成功其实失败」的调用 | [`11-model-errors-finish-reasons.sql`](11-model-errors-finish-reasons.sql) |
| 哪个工具最不稳定 | [`12-tool-calls.sql`](12-tool-calls.sql) |
| 哪次对话陷入循环 | [`13-react-rounds.sql`](13-react-rounds.sql) |
| `attribute` 怎么取值 | [`14-attribute-decode.sql`](14-attribute-decode.sql) |

口径的完整定义在 [`docs/data-specs/metrics.md`](../docs/data-specs/metrics.md) 与 [`docs/guides/query-and-analysis.md`](../docs/guides/query-and-analysis.md)；这里只存放可执行的语句。

## 使用前提

- 语句在控制台「检索分析」中执行，检索区留空或填 `*`，分析区粘贴 `|` 之后的 SQL。
- 字段名区分大小写。`traceID`、`spanID`、`parentSpanID`、`duration`、`statusCode` 在顶层；业务语义在 `attribute` 里。
- 已建 JSON 子字段索引时用 `"attribute.gen_ai.span.kind"` 这种带引号的写法；未建索引时用 [`14-attribute-decode.sql`](14-attribute-decode.sql) 的 `json_extract_scalar`。
- 数值字段可能为空或类型不符，统一用 `try(CAST(... AS bigint))` 处理，避免整条语句失败。
- 成本单价是示例值，上线前换成控制台「系统设置 → 成本估算」里的真实单价。

## 改语句时的三条约定

1. **请求类口径只用 Root Span**：`WHERE "parentSpanID" = ''`，再 `COUNT(DISTINCT traceID)`。
2. **Token 只统计 chat Span 并按 spanID 去重**：agent Span 的 usage 是聚合值，与 chat 相加会翻倍。
3. **错误判定是双轨**：`statusCode IN ('ERROR','2')` 或 `finish_reasons` 含 `error` / `aborted`；`length` 属于截断，不算错误。

## 校验

新增或修改语句后，跑一次结构与链接检查：

```bash
python scripts/check-links.py
```
