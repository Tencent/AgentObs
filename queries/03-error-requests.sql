-- 用途：列出失败的请求，回答「哪几次 AI 没做对」。
-- 口径：只看 Root Span；statusCode 兼容字符串 'ERROR' 与数值 '2' 两种写法。
-- 依赖：traceID、parentSpanID、statusCode、statusMessage

* | SELECT traceID, statusCode, statusMessage
WHERE "parentSpanID" = ''
  AND statusCode IN ('ERROR', '2')
