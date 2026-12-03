# 迁移与对外发布说明（内部）

> 本文件面向内部维护者，记录「从 iWiki 知识库迁移到本仓库」的映射关系、排除项与对外发布前待办。
> **对外发布时应从镜像中排除本文件。**

## 1. 源 → 目标映射

| 源（iwiki-agentobs） | 目标（本仓库） | 状态 |
|---|---|---|
| 01-产品总览/01-产品定位与核心概念.md | docs/overview/what-is-agentobs.md | 已迁移（已对外化） |
| 01-产品总览/02-控制台功能地图.md | docs/overview/console-guide.md | 已迁移 |
| 02-数据规范/01-Trace与Span字段规范.md | docs/data-specs/trace-span-spec.md | 已迁移 |
| 02-数据规范/02-指标口径与计算规则.md | docs/data-specs/metrics.md | 已迁移 |
| 03-接入指南/01-接入方式总览与鉴权矩阵.md | docs/getting-started/quickstart.md + auth-and-access.md | 已迁移 |
| 03-接入指南/02-Agent工具接入（onesuite-pilot）.md | docs/integrations/onesuite-pilot.md | 已迁移 |
| 03-接入指南/03-框架SDK接入.md | docs/integrations/frameworks-sdk.md | 已迁移 |
| 03-接入指南/04-Langfuse SDK接入.md | docs/integrations/langfuse-sdk.md | 已迁移 |
| 03-接入指南/05-DeepSeek Harness接入.md | docs/integrations/deepseek-harness.md | 已迁移 |
| 05-Skill与工具/01-Agent可观测Skill.md | docs/integrations/agentobs-skill.md | 已迁移 |
| 04-分析与AI诊断/01-查询分析与SQL实践.md | docs/guides/query-and-analysis.md | 已迁移 |
| 06-测试验证与排障/03-问题排查手册.md | docs/guides/troubleshooting.md | 已迁移（仅用户面向项） |

## 2. 明确不进对外仓库的内容

| 源 | 原因 |
|---|---|
| 01-产品总览/03-竞品对标.md | 内部竞品口径 |
| 04-分析与AI诊断/02-AI分析与诊断闭环规划.md、03-安全审计规划.md、04-评估与数据集.md | 内部规划 |
| 06-测试验证与排障/01、02、04（走查复测、SDK/探针测试、控制台已知问题） | 内部测试结论 |
| 07-产品需求与规划/（全部） | 内部需求与路线图 |
| 各文档「待确认」小节 | 内部决策项 |
| 各文档「资料来源」小节 | 内部文件名/路径 |

## 3. 对外化处理清单

- 删除 iWiki/写写链接、内部提交号、内部源码路径、内部主题/应用名。
- 凭证一律 `<SecretId>` / `<SecretKey>` / `<UIN>` / `<TopicId>` 占位。
- 区分「已上线 / 规划中」，「规划中」明确标注。

## 4. 对外发布前待办

- [ ] 决定 License（文档 CC-BY / 代码 Apache-2.0，需开源审批）。
- [ ] 新建公开 GitHub 仓库并镜像（当前为工蜂内部仓库）。
- [ ] 法务/安全合规复核与敏感信息扫描。
- [ ] 英文版 `en/` 目录。
- [ ] 确认品牌名（AgentObs）与 repo 名（agent-observability）的对外口径。
