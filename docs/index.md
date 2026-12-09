# 文档导航

> AgentObs（腾讯云 Agent 可观测）文档总目录。按「了解产品 → 数据规范 → 接入 → 指南」组织。

## 阅读路径

| 角色 | 推荐阅读 |
|---|---|
| 新同学了解产品 | `overview/` → `data-specs/trace-span-spec.md` → `getting-started/quickstart.md` |
| 支持客户接入 | `getting-started/` → `integrations/` → `guides/troubleshooting.md` |
| 做数据分析/控制台开发 | `data-specs/` → `guides/query-and-analysis.md` |

## 目录

### 产品总览（overview）

- [AgentObs 是什么](overview/what-is-agentobs.md) — 产品定位、目标用户、接入类型、数据流
- [核心概念](overview/core-concepts.md) — 对象模型、Span 类型、关键字段、口径
- [产品优势与应用场景](overview/benefits-and-scenarios.md) — 产品优势、典型场景、落地路径
- [控制台功能地图](overview/console-guide.md) — 页面结构与各页面能力
- [使用限制与配额](overview/limits-and-quotas.md) — 接口频率、分页、体积、保留期，以及尚未核实的项

控制台入口：[Agent 可观测控制台](https://console.cloud.tencent.com/cls/agent/observe)。

### 动态与公告

- [动态与公告](announcements.md) — 产品动态、能力上线状态与版本公告

### 数据规范（data-specs）

- [Trace 与 Span 字段规范](data-specs/trace-span-spec.md) — 顶层/attribute/resource 字段、各 Span 类型
- [Trace 归一化](data-specs/trace-normalization.md) — 多来源字段统一为规范字段的规则
- [Langfuse SDK Trace 字段规范](data-specs/langfuse-field-spec.md) — Langfuse 类型应用的字段与检索
- [指标口径与计算规则](data-specs/metrics.md) — 请求/会话/Token/TTFT/错误/成本口径与 SQL

### 快速接入（getting-started）

- [快速接入](getting-started/quickstart.md) — 接入选型与最小步骤
- [鉴权与权限](getting-started/auth-and-access.md) — 凭证矩阵、CAM 权限、Endpoint

### 接入指南（integrations）

- [Agent 工具接入（onesuite-pilot）](integrations/onesuite-pilot.md)
- [Agent 工具接入（容器环境）](integrations/onesuite-pilot-container.md) — TKE 运行期 / 镜像两种方式
- [Onesuite-Pilot 版本说明](integrations/onesuite-pilot-versions.md)
- [Python 探针接入](integrations/python-agent.md) — 无侵入采集 Python 框架与模型 SDK
- [框架 SDK 接入总览](integrations/frameworks-sdk.md)
- [OpenAI Agents SDK 接入](integrations/openai-agents-sdk.md)
- [LangChain / LangGraph SDK 接入](integrations/langchain-sdk.md)
- [AgentScope SDK 接入](integrations/agentscope-sdk.md)
- [Spring AI SDK 接入](integrations/spring-ai-sdk.md)
- [Eino SDK 接入](integrations/eino-sdk.md) — ADK / Graph / Chain / Workflow 回调采集
- [trpc-agent-go 接入](integrations/trpc-agent-go.md) — Agent OTLP 或 Langfuse 语义上报
- [Langfuse SDK 接入](integrations/langfuse-sdk.md)
- [DeepSeek Harness 接入](integrations/deepseek-harness.md)
- [云产品接入](integrations/cloud-gateways.md) — AI 网关、ClawPro、模型路由 CMR、TokenHub
- [Agent 可观测 Skill](integrations/agentobs-skill.md)

### 指南（guides）

- [查询分析与 SQL 实践](guides/query-and-analysis.md)
- [数据集](guides/datasets.md) — 创建、管理和复用评估数据
- [AI 网关可观测最佳实践](guides/ai-gateway-best-practice.md)
- [ClawPro 销售 Agent 可观测最佳实践](guides/clawpro-best-practice.md)
- [AI 使用地图](guides/ai-usage-map.md) — AI 工具的任务路径、Demo、可运行示例
- [AI 接入工作流](guides/ai-onboarding.md) — 帮用户接入的 6 步流程：识别场景、选方式、收集三个值、配置、运行、验证
- [问题排查手册](guides/troubleshooting.md)

### API 参考（api）

- [Agent 应用 API 总览](api/README.md) — 域名、公共参数、接口清单与 SDK 通用写法
- [创建 Agent 应用](api/create-agent-application.md)
- [获取 Agent 应用列表](api/describe-agent-applications.md)
- [修改 Agent 应用](api/modify-agent-application.md)
- [删除 Agent 应用](api/delete-agent-application.md)
- [API Key 管理](api/api-key.md) — CreateApiKey、DescribeApiKeys、DescribeApiKey、ModifyApiKeyStatus、DeleteApiKey

### 机器可读契约（schemas 与 examples）

- [Trace Span JSON Schema](../schemas/trace-span.schema.json) — 字段规范的机器可读契约
- [数据样例](../examples/traces/) — 脱敏的 entry/agent/step/chat/tool 单 Span 样例，以及可直接校验的完整链路 `full-trace.json`
- [可运行示例](../examples/) — Python / Go / Java 接入示例
- [SQL 模板](../queries/README.md) — 一个问题一个文件，可直接粘到检索分析里执行
