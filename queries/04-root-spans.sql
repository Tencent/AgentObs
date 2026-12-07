-- 用途：取出所有 Root Span 原文，用于核对字段或导出成 JSON。
-- 口径：parentSpanID 为空。
-- 依赖：parentSpanID

* | SELECT *
WHERE "parentSpanID" = ''
