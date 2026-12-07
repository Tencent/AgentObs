-- 用途：找出「statusCode 正常但实际失败」的模型调用，例如被截断或被中止。
-- 口径：finish_reasons 含 error / aborted 即视为隐性异常；length 属于截断，不计入错误。
-- 依赖：attribute.gen_ai.request.model、attribute.gen_ai.response.finish_reasons

* | SELECT "attribute.gen_ai.request.model" AS model, COUNT(*) AS cnt
WHERE "attribute.gen_ai.response.finish_reasons" LIKE '%error%'
   OR "attribute.gen_ai.response.finish_reasons" LIKE '%aborted%'
GROUP BY model
