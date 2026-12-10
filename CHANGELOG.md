# CHANGELOG

本文件记录文档仓库的变更。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)。

## [Unreleased]

- 快速接入补全 LangChain SDK 适用框架：总对照表与场景表补「Deep Agents」，与 `frameworks-sdk.md`、`langchain-sdk.md` 口径一致（中英）。
- 统一控制台入口表述：将「腾讯云控制台 → 应用中心 → Agent 可观测」改为「CLS 控制台 → Agent 可观测」，中英文同步（快速接入、产品概述、控制台地图、Eino / LangChain 示例）。
- 新增 `queries/README.en.md`：英文版 SQL 模板索引，链接回原 `.sql` 文件；`build-llms-en.sh` 与 `en/llms.txt` 改为引用英文版，英文 `llms-full.txt` 不再内嵌中文 SQL 索引。
- `examples/README.md` 补齐「相关文档」段落，与英文版对齐。
- 新增 `docs/guides/ai-onboarding.md`（中英）：写给帮用户接入的 AI 的 6 步工作流（识别场景 → 选接入方式 → 收集地域 / Trace 主题 ID / API Key → 写配置 → 运行 → 验证），含变量名对照、失败现象对照与汇报格式；`AGENTS.md` 开头新增「按任务分流」，README、`llms.txt`、`docs/index.md` 与 AI 使用地图指向该页。
- 新增 `docs/api/api-key.md`（中英）：`CreateApiKey`、`DescribeApiKeys`、`DescribeApiKey`、`ModifyApiKeyStatus`、`DeleteApiKey` 参数、示例与 Python SDK 写法。
- 新增 `examples/python/agent-application/get_credentials.py`：查找或创建应用 → 取 Trace 主题 → 创建 API Key，输出各接入方式所需变量；SDK 依赖提升到 `tencentcloud-sdk-python>=3.1.223`；`.gitignore` 忽略 `.env`。
- 快速接入第 2 节改为「创建应用并准备三个值」，写明地域、Trace 主题 ID、API Key 的获取位置；第 6 节 Langfuse 补 API Key；onesuite-pilot `--agents` 说明改为可选（不填自动接入探测到的所有 Agent）。
- 修正过时描述：鉴权页开头补 API Key、匿名写入支持范围补 Pi、Java 缺凭证改为可用 API Key；DSH 与 onesuite-pilot 接入页核心结论补 API Key；排查手册与 Python 探针页新增上报 404 的处理；Python 探针注明 PyPI 当前为预发布版；`openai-sdk` 示例补依赖与模型变量并更正 Span 说明；AI 使用地图示例表补全；`llms.txt` 示例描述更新；README 与 `AGENTS.md` 占位符补 `<ApiKey>`。
- Langfuse SDK（OTLP 直传）支持 API Key：`CLS_API_KEY` 走请求头 `x-cls-apikey`，优先级 API Key > 云 API 长期密钥 > STS；同步接入页、鉴权矩阵、快速接入与 `examples/python/langfuse`（示例同时支持三种凭证）。
- onesuite-pilot（主机与容器）支持 API Key：安装参数 `--cls-api-key` / `-ClsApiKey`、配置字段 `flushers.cls.apiKey`，优先级 API Key > SecretId/SecretKey > UIN；同步鉴权矩阵、快速接入、版本说明与 `llms.txt`。
- `python/openai-agents`、`python/langchain` 示例改为 `CLS_API_KEY` 或 SecretId/SecretKey 二选一；AgentScope、框架 SDK 片段与 DSH 片段默认改用 API Key；补齐 Eino、OpenAI Agents、LangChain、DSH 英文页缺失的 API Key 说明。
- 快速接入新增「API Key 接入」：覆盖 Python 探针、LangChain、OpenAI Agents、AgentScope（Python/Java）、Spring AI、Eino、DSH、Pi，并补齐版本号。
- 鉴权矩阵与凭证变量表改为「API Key 优先」，说明与 SecretId/SecretKey 的优先级关系。
- 更新 SDK 版本：AgentScope Java 0.0.6、Spring AI 1.0.2、onesuite-pilot v1.2.12。
- Eino 示例支持 `CLS_API_KEY`；`java/spring-ai` 示例升级到 SDK 1.0.2。
- 新增 `scripts/validate-trace.py`：校验导出 Trace 的父子关系、时间包含与 Span 类型必填属性。
- 新增 `docs/overview/limits-and-quotas.md`（使用限制与配额，中英）：接口频率、分页边界、客户端体积默认值，并单列「待核实」项避免编造数值。
- 新增 `queries/`：14 个可直接执行的 SQL 模板，按「问题 → 文件」索引，正文改为链接到该目录。
- 新增 `examples/README.en.md`，英文读者不再掉回中文示例表。
- 新增完整链路样例 `examples/traces/full-trace.json`（entry → agent → step → chat / tool），并纳入 CI。
- `examples/README.md` 增加示例状态表（可运行 / 骨架 / 片段）与预期结果。
- `java/spring-ai` 示例改为「可运行」：SDK 已发布到 Maven Central，补充模型 API Key 配置。
- README 中英文版在控制台入口旁补充 Demo 环境链接。
- `llms.txt` 与 `en/llms.txt` 增加事实速查块（控制台、API、字段、口径、成功标准）。
- 快速接入文档增加本地结构校验步骤。
- 新增官网动态与公告中的 2026-10 / 2026-09 功能更新条目。
- 新增 AI 使用地图，集中展示任务路径、Demo 环境与可运行示例。
- 新增 Agent 应用 API 参考（创建/查询/修改/删除）及 Python 生命周期示例。
- 新增 OpenAI SDK、Spring AI、AgentScope Java 与 OpenCode/OpenClaw 接入示例。
- 新增 AgentScope Python 接入骨架、trpc-agent-go 直传示例，并补充 DeepSeek Harness 安装验证命令。
- 在 AGENTS.md 阅读顺序中补充 API 参考入口。

### Added
- 新增 `docs/announcements.md`（动态与公告入口）与 AI 网关 / ClawPro 两篇最佳实践。
- LangChain、OpenAI Agents 与 Python 探针示例升级为可触发工具调用的 ReAct 示例，并补充重复上报说明。
- 新增 Go 语言 Eino SDK 示例（`examples/go/eino`，内置桩模型，离线可跑）。
- 新增英文版 README（`README.en.md`），中英文入口互链。
- 新增整套英文文档（`en/docs/`，32 篇）与英文 AI 索引（`en/llms.txt`、`scripts/build-llms-en.sh`）。
- 新增 4 篇框架 SDK 独立指南：OpenAI Agents、LangChain/LangGraph、AgentScope、Spring AI。
- 新增 `docs/integrations/onesuite-pilot-container.md`（TKE 容器接入）与 `onesuite-pilot-versions.md`（版本说明）。
- `troubleshooting.md` 补充产品与接入 FAQ；`console-guide.md` 补充 Demo 环境与筛选字段映射。
- 新增 `docs/data-specs/langfuse-field-spec.md`（Langfuse 类型应用字段规范与检索）。
- 新增 `docs/integrations/eino-sdk.md`（Eino ADK / Graph / Chain / Workflow 接入）。
- 新增 `docs/integrations/python-agent.md`（Python 探针无侵入接入）。
- 新增 `docs/data-specs/trace-normalization.md`（Trace 归一化规则）。
- 新增 `docs/overview/benefits-and-scenarios.md`（产品优势与应用场景）。
- 新增 `docs/guides/datasets.md`（数据集创建与管理）。
- 新增 `docs/integrations/trpc-agent-go.md`（Agent OTLP / Langfuse 语义两方案）。
- 新增 `docs/integrations/cloud-gateways.md`（AI 网关 / ClawPro / 模型路由 CMR / TokenHub）。
- 在 README、总览、控制台地图、快速接入、索引中补充 Agent 可观测控制台入口。
- `quickstart.md`、`what-is-agentobs.md`、`auth-and-access.md` 同步接入类型与凭证矩阵。
- `trace-span-spec.md` 增加「数据样例与 Schema」交叉引用。
- 新增 `schemas/trace-span.schema.json`（字段规范 JSON Schema）与 `examples/traces/` 脱敏数据样例。
- 新增 `examples/python/langchain/` 可运行接入示例。
- 新增 `scripts/validate-samples.py`、`scripts/check-links.py` 与 `.github/workflows/ci.yml`。
- 新增 `CONTRIBUTING.md`、`CODE_OF_CONDUCT.md` 与 issue 模板。
- 初始化仓库骨架：`README.md`、`AGENTS.md`、`llms.txt`、`llms-full.txt`、`docs/index.md`。
- 新增产品总览、核心概念、控制台指南。
- 新增 Trace/Span 字段规范、指标口径与计算规则。
- 新增快速接入、鉴权与权限、各接入方式指南。
- 新增查询分析与问题排查指南。
