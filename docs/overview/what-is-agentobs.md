# AgentObs 是什么

> 说明 Agent 可观测（AgentObs）是什么、给谁用、与传统 APM 的区别、数据如何接入和流转。适合首次接触该产品的研发、运维、产品与运营同学，作为阅读其他文档前的统一背景。

## 核心结论

1. **定位**：AgentObs 是腾讯云的 Agent 可观测产品。它回答的不是传统 APM 的「系统稳不稳」，而是「这次 AI 做没做对、慢在哪、钱花在哪」。
2. **产品主线**：「看得见 → 看得懂 → 能优化」。目前「看得见」这一层（调用链、会话、仪表盘、快速接入）已上线，智能分析、告警、评估实验仍在推进。
3. **对象模型**：用户唯一需要创建的是「应用（Application）」，其余对象（服务、Agent、Session、Turn、Trace、Span、LLM Call、Tool Call、User）都从上报数据中识别。
4. **接入分五类**：Agent 工具类（本机 Coding Agent 采集器 + DeepSeek Harness 插件）、Python 探针类（无侵入）、框架 SDK 类、Langfuse 类、云产品类（规划中）。前四类已上线。
5. **数据流**：上报端写入日志主题（Trace 主题）→ 控制台通过 CQL/SQL 实时查询渲染。系统没有额外预聚合层，所有页面的数值都可以在检索分析中用 SQL 复现。

## 1. 产品定位

### 1.1 一句话定位

面向 Agent 应用，对每一次会话、每一轮推理、每一次模型和工具调用进行采集、存储、检索、分析与可视化。服务对象从运维扩展到研发、算法、产品和运营。

### 1.2 与传统 APM 的区别

| 维度 | 传统 APM | Agent 可观测 |
|---|---|---|
| 被观测对象 | 无状态微服务、接口、实例 | 有状态、多步骤、非确定性的 Agent 执行过程 |
| 调用路径 | 相对固定 | 由模型动态决定：是否调用工具、调用哪个、循环几轮 |
| 异常形态 | HTTP 5xx、超时、异常栈 | 很大一部分异常不体现在状态码上，例如 `finish_reasons` 为 `length` / `aborted` / `error`，或工具参数错误、循环调用、回答错误 |
| 核心问题 | 系统稳不稳 | 这次 AI 做没做对、慢在哪一步、Token 花在哪 |
| 关键数据 | 指标 + 日志 + Trace | 在其基础上增加输入输出消息、Token、模型、工具入参/出参、会话上下文 |

典型的隐性异常：一次 chat 调用推理失败（截断、中止、模型自报 error），但 `statusCode` 仍为 `OK`。只看状态码会漏掉，因此异常识别必须同时看 chat Span 的 `finish_reasons` 和工具 Span 的 `error.type`（「双轨识别」）。

### 1.3 产品形态

- 入口：腾讯云控制台 → 应用中心 →「Agent 可观测」卡片，进入后是应用列表。
- 控制台入口：[Agent 可观测控制台](https://console.cloud.tencent.com/cls/agent/observe)。
- 形态：进入应用后使用独立左侧导航（快速接入、概览、观测分析、评估和实验、运维配置），在产品内完成从接入到分析的全部操作。
- 托管方式：数据存放在客户账号下的日志集与日志主题中，存储、检索、权限与计费由平台提供。

## 2. 目标用户与典型场景

| 角色 | 核心问题 | 主要使用的页面 |
|---|---|---|
| Agent 研发工程师 | 线上「回答不对」，中间经历了什么；工具为什么失败 | 调用链、Trace 详情、会话 |
| 运维 / SRE | 现在有没有异常、哪个模型/工具变慢 | 概览（性能）、调用链筛选、告警（规划） |
| 业务负责人 / 产品 | 调用量、Token 和成本趋势，钱花在哪个 Agent 或模型上 | 概览（总览、成本&Token） |
| 算法 / Prompt 工程师 | 改 Prompt 或换模型后效果变好还是变差 | 评估与实验（规划） |
| 运营 / 管理者 | 谁在用、用得怎么样；团队内多款 Coding Agent 的用量与成本 | 概览 User 维度筛选、会话列表 |

典型场景：

1. **研发排障**：用户反馈某次回答有误，研发按 Session ID 或关键词定位会话，找到问题轮次，再进入 Trace 详情逐个 Span 查看模型入参、出参与工具返回。
2. **Coding Agent 统一纳管**：团队成员同时使用 CodeBuddy、Claude Code、Codex 等工具，各自安装一次本地采集器后，用量、Token 和成本统一汇集到同一个应用。
3. **成本盘点**：在成本&Token 仪表盘中按模型、按 Agent 查看 Token 构成，结合成本估算单价折算为金额。
4. **框架应用上线观测**：基于 LangChain、AgentScope 等框架的自研 Agent 引入 SDK 后，线上每次请求形成一棵 Trace 树，可回放 ReAct 轮次和工具调用。
5. **既有 Langfuse 用户迁移**：保留原有 Langfuse 埋点，改用 OTLP Exporter 写入日志主题，数据不出账号，也无需自建 ClickHouse。

## 3. 接入类型分类

### 3.1 五类接入

| 类别 | 接入载体 | 覆盖对象 | 用户需要做什么 | 状态 |
|---|---|---|---|---|
| Agent 工具类 | onesuite-pilot 本地常驻采集器；DeepSeek Harness 使用独立插件 | CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、MiMo Code、OpenCode、OpenClaw、Hermes、Pi Coding Agent 等，另加 DeepSeek Harness | 执行一条安装命令，或用 AI 工具中的 AgentObs Skill 一键接入；业务代码零改造 | 已上线 |
| Python 探针类 | `agentobs-instrument` + `tencentcloud-agentobs-python-agent` | OpenAI SDK、OpenAI Agents SDK、Anthropic SDK、LangChain/LangGraph、AgentScope、LiteLLM、Google ADK、Claude Agent SDK、MCP | 安装探针、配置环境变量，在原启动命令前加 `agentobs-instrument`；业务代码零改造 | 已上线 |
| 框架 SDK 类 | `tencentcloud-agentobs-sdk-*`（Python / Java / Go） | AgentScope（Python/Java）、OpenAI Agents SDK、LangChain/LangGraph、Spring AI、Eino | 引入依赖，初始化采集，关联会话与用户 | 已上线 |
| Langfuse 类 | Langfuse SDK + OpenTelemetry OTLP/HTTP Exporter，写入 `https://{region}.cls.tencentcs.com/v1/traces` | 已用 Langfuse 埋点的应用，以及暂未覆盖的框架或自研应用（兜底路径） | 新建 instrumentation 文件并在入口最先引入，原有埋点代码不改 | 已上线 |
| 云产品类 | 云产品（如模型路由 / 大模型网关）侧开启投递 | 经过网关的流量 | 在接入管理中按实例开启投递，不装 SDK、不改代码 | 规划中 |

### 3.2 数据档位

不同接入方式提供的数据深度不同，决定了应用能使用哪些分析。档位按实际上报的字段判定，与应用类型无关。

| 档位 | 数据 | 可用分析 | 典型来源 |
|---|---|---|---|
| L1 流量层 | 请求、Token、成本、模型、延迟、错误 | 概览、Token 分析 | 云产品网关投递 |
| L2 会话层 | 增加 `session.id`、用户标识 | 增加会话、用户归因 | — |
| L3 执行层 | 增加 LLM / TOOL Span 树 | 增加行为分析、执行质量、行为路径 | Agent 工具、框架 SDK、Langfuse |
| L4 全链路 | 增加后端服务 CLIENT / SERVER Span | 增加依赖与耗时归因 | 应用服务接入（规划） |

档位不足时，分析页显示说明（当前档位、为什么无法计算、达到哪个档位可用），不显示空图表。

## 4. 数据流

1. **采集**：本地采集器、SDK 或 Langfuse Exporter 在 Agent 运行时生成 Span。短生命周期进程退出前需调用 `shutdown`，否则最后一批数据可能丢失。
2. **写入**：调用写入接口（API 或 OTLP `/v1/traces`），按 SecretId/SecretKey 或匿名上传 + UIN 鉴权，写入应用对应的 Trace 日志主题。
3. **存储与索引**：创建应用时，系统在所选日志集下自动创建独立日志主题并完成索引初始化；数据按 OTLP 对齐字段落盘。
4. **查询与分析**：控制台通过 CQL/SQL 实时查询，无预聚合层；AI 分析、告警、评估消费同一套数据。

## 5. 与其他可观测的关系

AgentObs 的 Span 分层与「双轨异常识别」思路继承自 OpenClaw 全链路可观测与 ClawPro 运维观测阶段。当前 OpenClaw 只是 Agent 工具类中的一个接入对象，AgentObs 已发展成框架无关的通用产品。
