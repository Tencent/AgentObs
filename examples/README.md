# 示例与数据样例

本目录提供两类内容：

- `traces/`：脱敏后的 Span 数据样例（解析后的语义结构），可直接用于理解字段结构、测试解析逻辑、校验集成产物。
- `python/`：可运行的接入示例代码。

## 接入示例

| 示例 | 说明 |
|---|---|
| `python/langchain` | LangChain/LangGraph SDK 最小接入 |
| `python/python-agent` | 无侵入探针（`agentobs-instrument`） |
| `python/openai-agents` | OpenAI Agents SDK 接入 |
| `python/langfuse` | Langfuse 埋点 + OTLP 直传 |

## 数据样例说明

`traces/*.json` 是**解码后的语义结构**（`attribute` / `resource` 为对象）。原始日志中这两个字段是 JSON 字符串，读取时需先解码：

```sql
-- 原始日志中 attribute 是字符串
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model LIMIT 10
```

样例文件与 `schemas/trace-span.schema.json` 配套，可通过 `scripts/validate-samples.py` 校验一致性。

## 校验样例

```bash
pip install jsonschema
python scripts/validate-samples.py
```

## 数据样例清单

| 文件 | Span 类型 | 说明 |
|---|---|---|
| `entry-span.json` | ENTRY | 应用入口，Trace 根节点 |
| `agent-span.json` | AGENT | 一次 Agent 执行，含聚合 Token |
| `step-span.json` | STEP | 一次 ReAct 循环 |
| `chat-span.json` | CHAT | 一次模型调用（含工具调用意图） |
| `tool-span.json` | TOOL | 一次工具调用 |
