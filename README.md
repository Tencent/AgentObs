# AgentObs · 腾讯云 Agent 可观测

> 腾讯云 Agent 可观测产品。统一采集每一次会话、每一轮推理、每一次模型与工具调用，回答「这次 AI 做没做对、慢在哪一步、Token 花在哪」。

[English](README.en.md) | [简体中文](README.md)

入口：[Agent 可观测控制台](https://console.cloud.tencent.com/cls/agent/observe) ｜ [Demo 环境](https://clsdemo.qcloud.com/cls/agent/observe)（只读演示数据，不能写入或改配置）。

> **让 AI 帮你接入**：把本仓库交给你的 AI 编程助手，让它按 [`docs/guides/ai-onboarding.md`](docs/guides/ai-onboarding.md) 执行；如果客户端支持 Skill，直接安装 [Agent 可观测 Skill](https://skillhub.cn/skills/tencentcloud-agentobs-skill) 最省事。接入只需准备三个值：地域、Trace 主题 ID、API Key（获取方式见 [`docs/getting-started/quickstart.md`](docs/getting-started/quickstart.md) 第 2 节）。

## 这是什么

AgentObs 是腾讯云的 Agent 可观测产品。它面向 Agent 研发、运维（SRE）、业务负责人、算法与 Prompt 工程师，提供：

- **调用链**：还原「入口 → Agent → ReAct 轮次 → 模型/工具调用」的完整 Span 树。
- **会话回放**：像聊天记录一样完整回放多轮对话，中间的工具调用可展开。
- **指标与成本**：请求、Token、缓存命中、TTFT、工具调用、成本折算等口径统一。
- **多源接入**：覆盖本机 Coding Agent、主流 Agent 框架 SDK、Langfuse、DeepSeek Harness。
- **AI 友好**：字段规范、指标口径与查询语句全部沉淀为 Markdown，供 AI 工具直接读取与执行。
- **机器可读契约**：字段规范提供 JSON Schema 与数据样例，可校验上报数据、驱动集成。

产品主线是「**看得见 → 看得懂 → 能优化**」。当前「看得见」这一层（调用链、会话、仪表盘、快速接入）已上线，智能分析与评估实验正在推进。

## 快速开始

| 我想…… | 阅读 |
|---|---|
| 了解产品定位与核心概念 | [`docs/overview/what-is-agentobs.md`](docs/overview/what-is-agentobs.md) |
| 查看产品动态与公告 | [`docs/announcements.md`](docs/announcements.md) |
| 了解产品优势与典型场景 | [`docs/overview/benefits-and-scenarios.md`](docs/overview/benefits-and-scenarios.md) |
| 看懂对象模型与 Span 类型 | [`docs/overview/core-concepts.md`](docs/overview/core-concepts.md) |
| 开始接入（选型 + 快速接入） | [`docs/getting-started/quickstart.md`](docs/getting-started/quickstart.md) |
| 让 AI 帮我接入 | [`docs/guides/ai-onboarding.md`](docs/guides/ai-onboarding.md) |
| 配置凭证与权限 | [`docs/getting-started/auth-and-access.md`](docs/getting-started/auth-and-access.md) |
| 创建 API Key | [`docs/api/api-key.md`](docs/api/api-key.md) |
| 查询字段 / 指标口径 | [`docs/data-specs/trace-span-spec.md`](docs/data-specs/trace-span-spec.md) · [`docs/data-specs/metrics.md`](docs/data-specs/metrics.md) |
| 接入某个具体框架或工具 | [`docs/integrations/`](docs/integrations/) |
| 用 AI 快速接入或查询 | [`docs/guides/ai-usage-map.md`](docs/guides/ai-usage-map.md) |
| 用数据集沉淀评估样本 | [`docs/guides/datasets.md`](docs/guides/datasets.md) |
| 管理应用的 API | [`docs/api/README.md`](docs/api/README.md) |
| 排查问题 | [`docs/guides/troubleshooting.md`](docs/guides/troubleshooting.md) |
| 确认频率、分页、体积与保留期限制 | [`docs/overview/limits-and-quotas.md`](docs/overview/limits-and-quotas.md) |
| 直接取一条现成的 SQL | [`queries/README.md`](queries/README.md) |
| 校验上报数据 / 参考数据样例 | [`scripts/validate-trace.py`](scripts/validate-trace.py) · [`schemas/trace-span.schema.json`](schemas/trace-span.schema.json) · [`examples/traces/`](examples/traces/) |

完整导航见 [`docs/index.md`](docs/index.md)，AI 工具请从 [`AGENTS.md`](AGENTS.md)（按任务分流）/ [`llms.txt`](llms.txt) 开始读。

## 仓库结构

```
.
├── README.md            # 产品与仓库说明
├── README.en.md         # 产品与仓库说明（英文版）
├── AGENTS.md            # 面向 AI 代理的仓库使用说明
├── llms.txt             # LLM 文档索引（llmstxt.org 规范）
├── llms-full.txt        # 全部文档全文
├── CHANGELOG.md         # 文档变更记录
├── CONTRIBUTING.md      # 贡献指南
├── CODE_OF_CONDUCT.md   # 行为准则
├── SECURITY.md          # 安全与上报说明
├── schemas/             # JSON Schema（机器可读字段契约）
├── queries/             # 可直接执行的 SQL 模板（一个问题一个文件）
├── examples/
│   ├── traces/          # 脱敏数据样例（entry/agent/step/chat/tool）
│   ├── python/          # 可运行 Python 接入示例
│   ├── go/              # 可运行 Go 接入示例
│   ├── java/            # Spring AI / AgentScope Java 接入示例
│   └── agent-tools/     # OpenCode / OpenClaw 等本机 Agent 安装与验证
├── scripts/             # 构建与校验脚本
├── .github/             # CI 与 issue 模板
└── docs/
    ├── overview/        # 产品总览、核心概念、控制台
    ├── getting-started/ # 快速接入、鉴权与权限
    ├── data-specs/      # Trace/Span 字段规范、指标口径
    ├── integrations/    # 各接入方式指南
    ├── guides/          # 查询分析、问题排查
    └── api/             # Agent 应用管理 API 参考
```

## 文档约定

- 文档中的密钥、Token、UIN 等一律使用 `<ApiKey>`、`<SecretId>`、`<SecretKey>`、`<UIN>`、`<TopicId>` 占位，仓库中**不含任何真实凭证**。
- 字段规范与指标口径以线上实际存储格式为准，SQL 示例可直接在「检索分析」中运行。
- 文档以中文为主，英文版入口见 `README.en.md`；完整英文文档在 `en/docs/`（默认仍为中文）。

## 校验与 CI

```bash
bash scripts/build-llms.sh          # 重建 llms-full.txt
python scripts/check-links.py       # 检查文档内部相对链接
python scripts/validate-samples.py  # 校验数据样例（需 pip install jsonschema）
```

`.github/workflows/ci.yml` 在 push/PR 时自动执行上述检查（镜像到 GitHub 后生效）。

## License

本仓库采用 [Apache License 2.0](LICENSE) 许可。
