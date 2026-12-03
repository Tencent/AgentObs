# 控制台功能地图

> 说明 AgentObs 控制台的页面结构与各页面的核心能力，帮助用户快速找到「在哪里看什么」。适合初次使用控制台的用户，以及需要向客户介绍产品形态的同学。

## 核心结论

1. 控制台入口：[Agent 可观测控制台](https://console.cloud.tencent.com/cls/agent/observe)（腾讯云控制台 → 应用中心 →「Agent 可观测」），进入后是应用列表；进入某个应用后使用独立左侧导航。
2. 应用是唯一需要创建的对象，创建时选择名称、地域、日志集，系统自动创建 Trace 日志主题并初始化索引。
3. 应用内主要页面：快速接入、概览（仪表盘）、调用链、会话、评估和实验（规划）、运维配置（系统设置）。
4. 颜色规则贯穿全站：正向指标上涨显示绿色，反向指标（错误、耗时、超时率）上涨显示红色；成本&Token 页统一使用正向色。
5. 本指南描述「已上线」能力，规划中的页面会明确标注。

未接入时可先访问 [AgentObs Demo 环境](https://clsdemo.qcloud.com/cls/agent/observe) 预览页面（演示数据，不支持写入与配置修改）。

## 1. 应用管理

### 1.1 创建应用

| 字段 | 说明 |
|---|---|
| 应用名称 | 必填，首尾空格自动去除，创建后可修改 |
| 地域 | 必填，默认广州，创建后不可修改 |
| 日志集 | 必填，只列出当前地域的日志集；多个应用可共用一个日志集，末项为「+ 新建日志集」 |

创建后会在所选日志集下自动创建独立的日志主题并完成索引初始化；接入指引在应用内的「快速接入」中查看。

### 1.2 重命名与删除

- **重命名**：只修改显示名称，AppID 与已接入的上报配置不受影响。
- **删除（二次确认）**：「同时删除关联的日志主题」默认不勾选。不勾选时只解除托管关系、保留主题与数据；勾选后才会删除该应用的主题。日志集在任何情况下都不会被删除。

## 2. 快速接入

入口：应用详情 → 快速接入。页面形态因应用接入类型而异（Agent 类型 / Langfuse 类型）。

### 2.1 Agent 类型应用

步骤：① 选择接入方式 → ② 配置并完成接入。左侧是接入对象卡片列表。

| 分组 | 已支持 |
|---|---|
| Agent 工具 | CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、MiMo Code、OpenCode、OpenClaw、Hermes、Pi Coding Agent、DeepSeek Harness |
| Agent 框架 | AgentScope（Python/Java）、OpenAI Agents SDK、LangChain/LangGraph、Spring AI、Eino |

每个接入对象提供两种方式：

| 方式 | 内容 |
|---|---|
| AI 接入 | 生成一段提示词，交给支持 Skill 的 AI 工具执行 AgentObs Skill，自动完成安装与验证；SecretId/SecretKey 只在本机环境变量中配置，不写入对话 |
| 手动接入 | 「配置接入信息」（操作系统、鉴权方式、高级设置）→「执行安装」（分步骤代码块）→ 验证上报 |

鉴权：Agent 工具与 DeepSeek Harness 可选 SecretId/SecretKey 或匿名写入；5 个框架只提供 SecretId/SecretKey。

### 2.2 Langfuse 类型应用

页面只有「配置并完成接入」。配置项：开发语言（Python / TypeScript·Node.js）、鉴权（SecretId/SecretKey 或 STS 临时密钥）、接入网络（公网/内网）。步骤为：配置 `.env` → 安装依赖 → 创建 instrumentation 文件 → 在业务入口第一行引入 → 验证上报。

验证上报可在检索分析中执行：

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

## 3. 概览（仪表盘）

| Tab | 回答的问题 | 主要内容 |
|---|---|---|
| 总览 | 今天的调用量、Token、模型调用次数比昨天好还是坏 | 6 个 KPI（Agent 数、请求数、模型调用次数、输入/输出/总 Token，带昨日同比）；请求/错误趋势；模型调用趋势；按 Agent、按 Agent × 模型 Top10；Token 分布直方图（叠加 P50/P90/P99） |
| 性能 | 哪个时段慢，是整条 Trace 慢还是某次 LLM 调用慢 | 请求与模型两组 KPI；请求耗时分布与分位趋势；模型耗时分布；模型调用次数与平均耗时 Top10；Agent × 模型明细表 |
| 成本&Token | 钱花在哪里 | 输入/输出/总量及平均值 KPI；Token 趋势；单次 LLM 与整请求 Token 分布；按 Agent/模型 Top10；按模型 TPS；成本明细表 |
| 应用观测 | Agent 框架本身运行得怎么样 | Span 类型分布与平均耗时；LLM 组（调用/错误、耗时分位、TTFT 分位）；TOOL 组（调用/错误、平均耗时）；AGENT/STEP 耗时分位 |

筛选器：支持服务（主维度，固定显示）、User ID、User Name、模型等；选中后立即刷新。不提供 Agent 筛选项，因为 `agent.name` 常缺失或固定为 `main`，不具备区分度。

| 筛选项 | Agent 接入类型字段 | Langfuse 接入类型字段 |
|---|---|---|
| 用户 ID | `attribute.gen_ai.user.id` | `attribute.user.id` |
| 用户名 | `attribute.gen_ai.user.name` | 暂不支持 |
| 服务名 | `resource.service.name` | `service` |

## 4. 调用链

| 区域 | 说明 |
|---|---|
| 视图 | Traces（每行一条 Trace，以根 Span 为准）/ Observations（按 Span 平铺） |
| 筛选 | Trace/Span 状态、Span 类型（仅 Observations）、Trace ID/Session ID、模型、ReAct 轮次范围（可找出死循环）、耗时、Token/成本 |
| 列表列 | 状态、时间、Trace ID、Input（前 200 字）、Output、Operation、耗时、Tokens、费用、Session ID、User ID/User Name、Metadata |
| 行交互 | 点击整行打开 Trace 详情抽屉，列表保留在背景中；ERROR 行左侧红色边框与 ERROR 标识 |
| 检索栏 | 支持 KV 检索；AI 自然语言入口规划中 |

检索语法沿用：`key:value`、大写 `AND / OR / NOT`、`>` `<` 比较、`[a TO b]` 区间、`*` 通配、`"短语"`。示例：

```text
status:ERROR duration:>5000 model:gpt-4o
```

## 5. Trace 详情

以抽屉形式从右侧打开，宽度可拖拽，支持上一条/下一条切换。

| 区域 | 内容 |
|---|---|
| 头部 | Trace ID、开始/结束时间、耗时、Tokens、费用、模型等摘要字段 |
| Span 树 | 缩进 + 连接线表达层级；每行显示类型图标、名称、耗时、Tokens（仅 LLM）、错误标记 |
| Span 详情 | 按类型自适应：LLM 显示 Input/Output/Metadata；TOOL 显示参数/返回值/Metadata；AGENT 显示 Input/Output；STEP 显示 Metadata |
| Formatted / JSON | 每个 Span 可在人类可读格式与原始 JSON 树之间切换 |
| Observations | AGENT 类型 Span 下的扁平时间线 |
| AI 分析 | 对当前 Trace 做异常诊断并给出建议（开放范围以线上为准） |

## 6. 会话

### 6.1 会话列表

列：会话 ID、开始时间、会话跨度、Traces Count、首次输入、最后输出、User ID、Tokens、费用。检索支持 KV 检索加左侧筛选。

### 6.2 会话详情

- 头部 KPI：起始时间、会话跨度、Trace 数、LLM 调用数、总 Token、总成本、用户数。
- **对话 Tab**：按轮次（Turn）从上到下渲染「用户消息 → Agent 回复」，中间工具调用可展开；支持消息目录、全部展开/收起、单轮 Tokens 与费用明细、Markdown 渲染。
- **调用链视图**：在会话中切换 Trace，点击进入对应 Trace 详情。

## 7. 系统设置

| 子页 | 内容 |
|---|---|
| 应用信息 | 应用名称（可编辑）、AppID、地域、创建时间；绑定日志集与日志主题；删除应用 |
| 成本估算 | 按模型配置输入/输出/缓存读/缓存写单价；预置模型不可编辑删除，可新增自定义模型 |
| 错误规则 | 预置规则（Root 状态码异常、Root finish_reasons 异常、LLM 调用失败、TOOL 调用失败、AGENT 执行失败、finish_reasons 含 error/aborted 等）；支持新增、编辑、启用/停用 |
| 权限策略 | 观测只读 / 研发排障 / 应用管理员 / 自定义四种角色；权限矩阵覆盖产品侧、数据侧、运维侧 |
| 模型接入 | 评估所用模型的自有接入（敬请期待） |

设计原则：不展示尚未实现的配置项；成本单价和异常判定统一放在系统设置中，跨页面复用。

## 8. 评估和实验（规划）

数据集、评估、实验规划方向：坏例一键加入数据集、LLM-as-Judge 自动打分、人工标注队列、多版本 Prompt/模型跑批与 A/B 对比。
