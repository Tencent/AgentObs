-- 用途：首 Token 时延（TTFT）均值与 P90，按模型对比。
-- 口径：只统计有 TTFT 的调用；非流式调用不产生该字段，按「不参与统计」处理，不能记 0。
-- 依赖：attribute.gen_ai.response.time_to_first_token_ms

attribute.gen_ai.span.kind:"chat"
| SELECT "attribute.gen_ai.request.model" AS model,
  AVG(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double))) AS avg_ttft_ms,
  APPROX_PERCENTILE(try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)), 0.9) AS p90_ttft_ms
WHERE try(CAST("attribute.gen_ai.response.time_to_first_token_ms" AS double)) > 0
GROUP BY model
