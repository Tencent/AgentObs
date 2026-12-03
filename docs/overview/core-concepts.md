# 核心概念：对象模型与 Span 类型

> 说明 AgentObs 如何用「应用 / 服务 / Agent / Session / Turn / Trace / Span」等对象描述 Agent 运行过程，以及 Span 的类型划分、关键字段和口径约定。适合做数据校验、写查询、开发接入 SDK 与产品设计的同学。

## 核心结论

1. 用户只需要创建「应用（Application）」；服务、Agent、Session、Turn、Trace、Span、LLM Call、Tool Call、User 都从上报数据中识别。
2. 采用 **per-turn Trace 模型**：用户每发起一次交互（turn）生成一条独立 Trace，同一会话的多条 Trace 通过 `gen_ai.session.id` 关联。
3. Span 按语义分为 `entry / session / agent / step / chat / tool`（核心六类）与 `chain / retriever / rerank`（LangChain/RAG 可选类），由 `attribute.gen_ai.span.kind` 区分。
4. Trace 树沿「入口 → Agent → ReAct 轮次 → 模型/工具调用」逐层展开；子 Agent 挂在触发它的工具调用下。
5. 物理形态：每个 Span 在 CLS 中落为一条日志，链路结构字段在顶层，业务语义在 `attribute`（JSON 字符串）内。

## 1. 对象一览

| 对象 | 含义 | 产生方式 | 关键字段 / 标识 |
|---|---|---|---|
| 应用（Application） | 独立工作空间与权限边界，承担数据隔离、权限隔离、配额与计费归属 | 用户创建（唯一需要创建的对象） | AppID；绑定日志集与日志主题 |
| 服务 | 上报方声明的服务名，主筛选与聚合维度 | 从上报数据中识别 | `service.name` |
| Agent | 一个可运行的智能体，承担执行与归因 | 从上报数据中识别 | `gen_ai.agent.name` / `gen_ai.agent.id` |
| Session（会话） | 一次多轮对话或任务上下文 | 从上报数据中识别 | `gen_ai.session.id` |
| Turn（轮次） | 会话内一轮「用户提问 → Agent 最终回复」 | 从上报数据中识别 | `gen_ai.turn.id` |
| Trace | 一次请求或任务的完整调用链 | 从上报数据中识别 | `traceID` |
| Span | Trace 中的一个步骤，带父子关系 | 从上报数据中识别 | `spanID`、`parentSpanID`、Span 类型 |
| LLM Call | 一次模型调用，即 LLM（chat）Span | 从上报数据中识别 | 模型名、Token、`finish_reasons`、TTFT |
| Tool Call | 一次工具调用，即 TOOL Span | 从上报数据中识别 | 工具名、`call.id`、入参、返回、错误类型 |
| User | 终端用户或 Coding Agent 的使用者 | 上报时携带 | `user.id`、`user.name`（相互独立） |
| Token / 成本 | Token 用量及按单价折算的金额 | Token 来自上报；单价在控制台配置 | `gen_ai.usage.*` × 成本估算单价 |

## 2. 对象关系

```text
应用（Application，用户创建，对应日志集下的独立日志主题）
 └─ 服务（service.name，主筛选维度）
     └─ Session（gen_ai.session.id，多轮会话）
         └─ Turn（一轮问答；通常 1 个 Turn = 1 条 Trace）
             └─ Trace（traceID）
                 └─ ENTRY   enter_application         应用入口（根 Span）
                     └─ AGENT  invoke_agent {name}     一次 Agent 执行
                         └─ STEP  react round_N        一次 ReAct 思考-行动循环
                             ├─ LLM   chat {model}     模型调用 → LLM Call
                             └─ TOOL  execute_tool {tool}  工具调用 → Tool Call
User（user.id / user.name）横切 Session 与 Trace，作为筛选与归因维度
```

## 3. Span 类型

| Span 类型 | `gen_ai.operation.name` | 含义 | 典型数据 |
|---|---|---|---|
| ENTRY | `enter_application` | 应用入口，Trace 根节点 | 入口类型、平台、首次输入 / 最后输出 |
| SESSION | `session` | 会话容器 | 会话 key（部分接入方式上报） |
| AGENT | `invoke_agent` | 一次 Agent 执行 | Agent 名、轮次数、工具调用数、汇总 Token |
| STEP | `react` | 一次 ReAct 循环 | `gen_ai.react.round`、本轮结束原因 |
| LLM | `chat` | 一次模型调用 | 模型、输入/输出/缓存 Token、`finish_reasons`、TTFT、消息原文 |
| TOOL | `execute_tool` | 一次工具调用 | 工具名、入参、返回、耗时、错误类型 |
| CLIENT / SERVER / DB / MQ | — | Agent 出站调用、被调服务、数据库、消息队列 | HTTP 请求、SQL、消息体（规划中） |

## 4. 关键字段

| 分组 | 字段 | 用途 |
|---|---|---|
| 链路结构 | `traceID`、`spanID`、`parentSpanID`、`name`、`statusCode`、`statusMessage`、`start`、`end`、`duration` | 还原 Span 树，计算耗时，过滤异常 |
| 类型与归属 | Span 类型字段、`service.name`、`gen_ai.agent.name`、`gen_ai.session.id`、`user.id`、`user.name` | 分组、筛选、归属 |
| 模型 | `gen_ai.request.model`、`gen_ai.response.model`、`gen_ai.response.finish_reasons`、`gen_ai.response.time_to_first_token_ms` | 模型维度分析、隐性异常识别、TTFT |
| Token | `gen_ai.usage.input_tokens`、`output_tokens`、`total_tokens`、`cache_read.input_tokens`、`cache_creation.input_tokens` | 成本与缓存效率 |
| 消息 | `gen_ai.input.messages`、`gen_ai.output.messages` | 对话回放、Trace 详情 Input/Output |
| 工具 | `gen_ai.tool.name`、`gen_ai.tool.call.id`、`gen_ai.tool.call.arguments`、`gen_ai.tool.call.result`、`gen_ai.tool.error.type` | 工具统计与排障 |
| ReAct | `gen_ai.react.round`、`gen_ai.agent.step_count`、`gen_ai.agent.tool_call_count` | 推理深度、死循环识别 |

物理形态：每个 Span 在 CLS 中落为一条日志，链路结构字段位于顶层，语义字段放在 `attribute` 内，开启 JSON 索引后可单独检索聚合，例如 `"attribute.gen_ai.span.kind":LLM`。

## 5. 口径约定（易错点）

| 口径 | 约定 | 原因 |
|---|---|---|
| Trace 归属会话 | 以根 Span（`parentSpanID` 为空）上的 `session.id` 为准 | 并发场景下子 Span 若被错误挂载，可能携带其他会话的 ID |
| 整请求 Token | 用 AGENT 根 Span 的 `total_tokens`，或对各 LLM Span 做去重求和 | 避免多层累加导致重复计算 |
| Agent 名称 | 按 `gen_ai.agent.name` → 解析 `invoke_agent {name}` → 框架专有字段 → 回退 `service.name` 的顺序取值 | `agent.name` 常缺失或固定为 `main`，不适合做主筛选维度 |
| 异常 | `statusCode = ERROR`，或 `finish_reasons` 含 `error` / `aborted`（`length` 视为截断） | 覆盖隐性异常 |
| User | User ID 与 User Name 分开处理，不合并为「用户」 | 二者不保证一一对应 |
| 成本 | 前端按「(输入 − 缓存读) × 输入单价 + 缓存读 × 缓存单价 + 输出 × 输出单价」实时折算 | OTel 无 cost 字段；价格表没有的模型显示 ¥0 |

## 6. 名词表

- **TTFT（Time To First Token）**：从请求发出到首个 token 返回的时延，单位为毫秒，字段 `gen_ai.response.time_to_first_token_ms`。
- **ReAct 轮次**：Agent「思考-行动」循环的轮数，字段 `gen_ai.react.round`。
- **双轨识别**：异常识别同时看 chat Span 的 `finish_reasons` 与 tool Span 的 `error.type`，避免只依赖状态码漏掉隐性异常。
