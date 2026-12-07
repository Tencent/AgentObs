-- 用途：找出 ReAct 轮次异常多的 Trace，常见于工具反复失败或模型陷入循环。
-- 口径：取每个 Trace 内 gen_ai.react.round 的最大值，超过 10 轮才输出。
-- 依赖：traceID、attribute.gen_ai.react.round

* | SELECT traceID, MAX(try(CAST("attribute.gen_ai.react.round" AS bigint))) AS rounds
WHERE "attribute.gen_ai.react.round" IS NOT NULL
GROUP BY traceID
HAVING rounds > 10
ORDER BY rounds DESC
LIMIT 50
