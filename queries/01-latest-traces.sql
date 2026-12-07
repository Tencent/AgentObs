-- 用途：看最近写了什么。排查「数据有没有进来」的第一条语句。
-- 口径：不过滤 Span 类型，按写入时间倒序取 10 条。
-- 依赖：traceID、spanID、name、duration、statusCode、__TIMESTAMP__

* | SELECT traceID, spanID, name, duration, statusCode
ORDER BY __TIMESTAMP__ DESC
LIMIT 10
