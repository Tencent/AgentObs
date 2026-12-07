-- 用途：按模型折算成本。单价为示例值，必须换成控制台「系统设置 → 成本估算」里的真实单价。
-- 口径：成本 = (输入 - 缓存读 - 缓存写) × 输入单价 + 缓存读 × 缓存读单价 + 输出 × 输出单价。
-- 依赖：attribute.gen_ai.request.model、attribute.gen_ai.usage.*

* | SELECT "attribute.gen_ai.request.model" AS model,
  SUM((COALESCE("attribute.gen_ai.usage.input_tokens", 0)
       - COALESCE("attribute.gen_ai.usage.cache_read.input_tokens", 0)
       - COALESCE("attribute.gen_ai.usage.cache_creation.input_tokens", 0)) / 1000000.0 * 0.014
    + COALESCE("attribute.gen_ai.usage.cache_read.input_tokens", 0) / 1000000.0 * 0.014
    + COALESCE("attribute.gen_ai.usage.output_tokens", 0) / 1000000.0 * 0.06) AS cost
WHERE "attribute.gen_ai.span.kind" = 'chat'
GROUP BY model
