-- 用途：按模型看 Token 消耗占比。
-- 口径：只统计 chat Span；total_tokens 缺失时用 input + output 兜底。
-- 注意：多轮对话里同一 Span 可能重复上报，需要严格去重时改用 06-token-breakdown.sql 的按 spanID 聚合写法。
-- 依赖：attribute.gen_ai.request.model、attribute.gen_ai.usage.*

* | SELECT "attribute.gen_ai.request.model" AS model,
  SUM(COALESCE("attribute.gen_ai.usage.total_tokens",
      COALESCE("attribute.gen_ai.usage.input_tokens", 0)
      + COALESCE("attribute.gen_ai.usage.output_tokens", 0))) AS total_tokens
WHERE "attribute.gen_ai.span.kind" = 'chat'
GROUP BY model
ORDER BY total_tokens DESC
