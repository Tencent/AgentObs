-- 用途：Token 总量拆分（输入 / 输出 / 缓存读 / 缓存写 / 推理）。
-- 口径：只统计 chat Span，按 spanID 去重。agent Span 上的 usage 是聚合值，不能与 chat 相加。
-- 依赖：spanID、attribute.gen_ai.span.kind、attribute.gen_ai.usage.*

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
