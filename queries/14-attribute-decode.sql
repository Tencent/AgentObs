-- 用途：原始日志里 attribute 与 resource 是 JSON 字符串，按字段取值前需要先解码。
-- 口径：单字段用 json_extract_scalar；需要整块结构时直接取 attribute 原文。
-- 依赖：attribute、resource

-- 取单个字段
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model
LIMIT 10

-- 取多个字段
* | SELECT json_extract_scalar(attribute, '$."gen_ai.span.kind"') AS kind,
  json_extract_scalar(attribute, '$."gen_ai.tool.name"') AS tool
LIMIT 10

-- 整块结构（排查字段缺失时用）
* | SELECT attribute, resource
LIMIT 1
