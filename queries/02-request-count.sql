-- 用途：请求数。仪表盘「请求数」口径与此一致。
-- 口径：Root Span（parentSpanID 为空）按 traceID 去重。不要直接 COUNT(*)。
-- 依赖：traceID、parentSpanID

* | SELECT COUNT(DISTINCT traceID) AS requests
WHERE "parentSpanID" = ''
