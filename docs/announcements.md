# 动态与公告

> 收录 Agent 可观测的产品动态、能力上线与版本公告。公告以线上发布为准，本页按时间补充。

## 产品动态

截至当前，已上线能力如下：

| 模块 | 状态 | 说明 |
|---|---|---|
| 应用管理 | 已上线 | 创建应用、地域与日志集、快速接入、应用列表 |
| 仪表盘 | 已上线 | 总览、性能、成本&Token、应用观测四个视图 |
| 调用链 | 已上线 | Traces / Observations 视图、筛选与详情 |
| 会话 | 已上线 | 按 Session 聚合多轮对话，会话级 Token 与成本 |
| 数据集 | 已上线 | 从 Trace 导入、文件上传、手工录入、导出与状态管理 |
| 接入能力 | 已上线 | 本机 Agent（主机/容器）、Python 探针、框架 SDK、Langfuse、云产品 |
| 评估与实验 | 规划中 | 评测、Prompt/模型跑批与 A/B 对比 |

## 功能更新

以下条目同步自官网「动态与公告」，按发布时间倒序整理：

| 动态 | 说明 | 时间 | 相关文档 |
|---|---|---|---|
| 扩展生态接入 | 新增 Eino、Spring AI、OpenClaw 2.0、OpenCode V2 接入。 | 2026-10 | [`integrations/eino-sdk.md`](integrations/eino-sdk.md) · [`integrations/spring-ai-sdk.md`](integrations/spring-ai-sdk.md) · [`integrations/onesuite-pilot.md`](integrations/onesuite-pilot.md) |
| 资源标签 | 创建应用时可为资源设置标签，结合权限策略按部门管理访问。 | 2026-10 | [`overview/console-guide.md`](overview/console-guide.md) |
| 分享筛选条件 | 筛选条件可随链接分享；有访问权限的同事打开链接可复现同一筛选结果。 | 2026-10 | [`overview/console-guide.md`](overview/console-guide.md) |
| 用户名模糊搜索 | 调用链视图支持按用户名模糊搜索。 | 2026-10 | [`overview/console-guide.md`](overview/console-guide.md) |
| 扩展生态接入 | 新增 OpenAI SDK、AgentScope Java、AgentScope Python、LangChain、LangGraph、Deepagents 接入。 | 2026-09 | [`getting-started/quickstart.md`](getting-started/quickstart.md) · [`integrations/frameworks-sdk.md`](integrations/frameworks-sdk.md) |
| 可观测内容脱敏 | 支持对密钥、身份证号等敏感信息脱敏，降低敏感信息暴露风险。 | 2026-09 | [`overview/what-is-agentobs.md`](overview/what-is-agentobs.md) |
| 自定义标识 | 支持自定义 Service Name 和 Agent 名称。 | 2026-09 | [`overview/core-concepts.md`](overview/core-concepts.md) |
| 数据归一化 | 服务端支持对 Langfuse、OTLP 数据做归一化，便于统一查看与分析。 | 2026-09 | [`data-specs/trace-normalization.md`](data-specs/trace-normalization.md) |
| 免登录 Demo | 支持免登录预览 Demo，无需先接入数据。 | 2026-09 | [AgentObs Demo 环境](https://clsdemo.qcloud.com/cls/agent/observe) |
| Trace 收藏 | 支持收藏 Trace，便于后续查找和复盘重点调用链。 | 2026-09 | [`overview/console-guide.md`](overview/console-guide.md) |
| 调用链和会话筛选 | 支持按 User ID、名称、输入、输出等条件筛选。 | 2026-09 | [`overview/console-guide.md`](overview/console-guide.md) |
| 数据集基础能力 | 数据集基础能力上线，支持集中管理评估数据。 | 2026-09 | [`guides/datasets.md`](guides/datasets.md) |

官网动态入口：[动态与公告](https://cloud.tencent.com/document/product/614/140981)。

## 公告

当前无独立公告。采集器与 SDK 的版本更新分别见：

- [`docs/integrations/onesuite-pilot-versions.md`](integrations/onesuite-pilot-versions.md) — Onesuite-Pilot 版本说明。
- [`CHANGELOG.md`](../CHANGELOG.md) — 本文档仓库变更记录。

## 更新约定

- 公告以线上发布为准，本页补充时记录日期、影响范围与说明，不编造日期。
- 产品能力变化同步更新上方「产品动态」表与 `docs/overview/what-is-agentobs.md`。

