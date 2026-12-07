-- 用途：工具调用次数与失败率，回答「哪个工具最不稳定」。
-- 口径：只统计 tool Span；errors 用 COUNT_IF 聚合。
-- 依赖：attribute.gen_ai.tool.name、statusCode

* | SELECT "attribute.gen_ai.tool.name" AS tool, COUNT(*) AS calls,
  COUNT_IF(statusCode IN ('ERROR', '2')) AS errors
WHERE "attribute.gen_ai.span.kind" = 'tool'
GROUP BY tool
ORDER BY calls DESC
LIMIT 20
