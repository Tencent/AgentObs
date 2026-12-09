# AGENTS.md

本文件面向在本仓库中工作的 AI 编码代理（Codex、Claude Code、CodeBuddy 等）以及任何通过 `llms.txt` 读取文档的 AI 工具。

## 先判断你的任务

| 你在做什么 | 从哪里开始 |
|---|---|
| **帮用户把他的应用接入 Agent 可观测** | [`docs/guides/ai-onboarding.md`](docs/guides/ai-onboarding.md)：6 步工作流（识别场景 → 选接入方式 → 收集地域 / Trace 主题 ID / API Key → 写配置 → 运行 → 验证）。客户端支持 Skill 时，优先安装 [Agent 可观测 Skill](docs/integrations/agentobs-skill.md) |
| 帮用户查询或分析已上报的数据 | [`docs/guides/query-and-analysis.md`](docs/guides/query-and-analysis.md) 与 [`queries/`](queries/README.md)，口径以 [`docs/data-specs/`](docs/data-specs/) 为准 |
| 回答产品问题 | [`llms.txt`](llms.txt) 速查块，再按需读 `docs/overview/` |
| 修改本仓库的文档或示例 | 继续阅读本文件的约定与编辑规范 |

无论哪种任务：不要让用户在对话中发送 API Key 或 SecretId/SecretKey；接入完成的标准是查到本次运行的 Trace，而不是安装成功。

## 仓库是什么

这是腾讯云「Agent 可观测」（AgentObs）的**官方文档仓库**，Markdown 为主，目标读者既有人类开发者，也有 AI 工具。产品让用户把 Agent 应用的会话、模型调用、工具调用采集到日志主题，再做检索、分析与可视化。

## 阅读顺序

1. `README.md` — 一句话定位与入口。
2. `docs/overview/what-is-agentobs.md` — 产品定位、目标用户、与传统 APM 的区别。
3. `docs/overview/core-concepts.md` — 对象模型（应用/会话/Turn/Trace/Span）与 Span 类型。
4. `docs/data-specs/` — 字段规范与指标口径（写查询、做集成前必读）。
5. `docs/data-specs/trace-normalization.md` — 多来源字段归一化规则。
6. `docs/getting-started/` + `docs/integrations/` — 接入方式（含 Python 探针与云产品）。
7. `docs/guides/` — 查询、数据集与问题排查。
8. `docs/api/` — Agent 应用管理 API 参考。

## 关键约定（务必遵守）

- **字段是权威**：所有查询、统计、集成都以 `docs/data-specs/` 为准。不要凭直觉发明字段名；字段命名以 OTel GenAI SemConv 为基底，业务语义在 `attribute` 内，运行环境在 `resource` 内。
- **一条日志 = 一个 Span**：`traceID/spanID/parentSpanID` 在顶层，`attribute`、`resource` 是 JSON 字符串。
- **指标口径有坑**：请求数按 Root Span 去重；Token 只统计 `chat` Span 并按 `spanID` 去重；agent Span 上的 usage 是聚合值，不能与 chat 相加。
- **凭证安全**：文档与代码示例一律使用 `<ApiKey>`、`<SecretId>`、`<SecretKey>`、`<UIN>`、`<TopicId>` 占位，绝不写入真实密钥、Token 或账号 UIN。
- **不虚构**：文档只描述已上线/已验证的能力，规划中的能力要明确标注「规划中」。不要编造不存在的 API、字段或版本号。
- **产品名统一**：对外名称为「Agent 可观测」（AgentObs），不写「Agent / LLM 应用可观测」。

## 编辑规范

- 文件名与目录用英文（小写 + 连字符），正文中文为主。
- 结论先行：每篇以 3–6 条「核心结论」开头，再展开。
- 多用表格对比；代码块标注语言。
- 新增/移动文档后，同步更新 `docs/index.md` 与 `llms.txt`，并重新生成 `llms-full.txt`。
- 英文文档位于 `en/docs/`，与 `docs/` 一一对应；改英文文档后同步更新 `en/docs/index.md`、`en/llms.txt`，并重新生成 `en/llms-full.txt`。
- 修改文档后在 `CHANGELOG.md` 追加一条记录。
- **SQL 一律双写**：新增或修改查询语句时，正文（`metrics.md` / `query-and-analysis.md`）保留讲解，同时在 `queries/` 放一份可直接执行的 `.sql` 文件，并更新 `queries/README.md` 的「问题 → 文件」表。文件头注释写清用途、口径和依赖字段。
- **限制类数字以文档为准**：频率、上限、保留期等数值以 `docs/overview/limits-and-quotas.md` 为准，不要估算；修改数值时同步更新该页与 `llms.txt` 速查块。

## 如何重建 llms-full.txt

```bash
./scripts/build-llms.sh
```

英文版：

```bash
./scripts/build-llms-en.sh
```

或手动：按 `llms.txt` 中的顺序，把每个文档的正文（去掉一级标题重复）拼接为单个 Markdown 文件。

## 机器可读契约

- 字段规范的 JSON Schema 在 `schemas/trace-span.schema.json`；修改字段后同步更新它和 `examples/traces/` 数据样例。
- `examples/traces/full-trace.json` 是一条完整链路（entry → agent → step → chat / tool），修改字段或父子关系后同步更新。
- 接入验证可用 `python scripts/validate-trace.py <导出的 JSON>`；它比 Schema 校验多查父子关系、时间包含和类型必填属性。
- 提交前运行 `python scripts/validate-samples.py`、`python scripts/check-links.py`、`bash scripts/build-llms.sh`。
