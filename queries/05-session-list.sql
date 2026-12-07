-- 用途：会话列表，按最后活跃时间倒序。
-- 口径：Session 归属取 Root Span 的 gen_ai.session.id，避免并发时子 Span 串号。
-- 依赖：attribute.gen_ai.session.id、traceID、start、end

* | SELECT CAST("attribute.gen_ai.session.id" AS varchar) AS session_id,
  COUNT(DISTINCT traceID) AS traces,
  MIN(start) AS first_start,
  MAX("end") AS last_end
WHERE "parentSpanID" = ''
GROUP BY session_id
ORDER BY last_end DESC
LIMIT 50
