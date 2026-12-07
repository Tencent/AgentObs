-- 用途：按 Span 名称定位哪一步在失败（模型调用、工具调用还是 Agent 层）。
-- 口径：statusCode 兼容 'ERROR' 与 '2'。
-- 依赖：name、kind、statusCode

* | SELECT name, kind, COUNT(*) AS cnt
WHERE statusCode IN ('ERROR', '2')
GROUP BY name, kind
ORDER BY cnt DESC
LIMIT 20
