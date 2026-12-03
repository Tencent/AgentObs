# Agent 可观测 Skill（tencentcloud-agentobs-skill）

> 说明「腾讯云 Agent 可观测 Skill」的定位、能力、安装与使用方式。Skill 面向在 AI 编程助手中工作的开发者，用自然语言完成「接入 + 验证 + 分析」。

## 核心结论

1. `tencentcloud-agentobs-skill` 是一个「接入 + 验证 + 分析」的编排型 Skill，把框架 SDK、本机 Coding Agent（onesuite-pilot）和 DeepSeek Harness 三类数据源统一接入 CLS Agent 可观测，再通过 SearchLog 回查与分析。
2. 成功标准唯一：只有 SearchLog 查到本次真实 Trace，且 Topic、父子结构、身份和时间窗口全部校验通过，才算「已验证」。
3. 凭证只通过环境变量或 Skill 专属凭证文件配置，不在对话中发送密钥。
4. 交互原则：先只读识别、先查已有接入，再建资源；一次只问一个阻塞问题。
5. Skill 源码采用 Apache-2.0 许可证。

## 1. 定位

Skill 面向在 AI 编程助手（WorkBuddy、CodeBuddy、Claude Code、Codex 等）中工作的开发者，解决两个阶段的问题：

| 阶段 | 解决的问题 | 结果 |
|---|---|---|
| 接入与验证 | 识别项目或本机 Agent，检查凭证与环境，准备日志集/应用/Topic，完成 SDK、Hook 或插件配置 | SearchLog 回查到一条结构完整的真实 Trace |
| 只读分析 | 分析错误、慢 Trace、Token、用户与会话质量 | 带时间范围、查询口径和 TraceID 证据的结论 |

## 2. 接入方式矩阵

| 类型 | 接入方式 | 说明 |
|---|---|---|
| 代码 SDK | Langfuse（Python/TypeScript） | 标准 OTLP/HTTP Exporter |
| 代码 SDK | OpenAI Agents SDK、AgentScope（Python/Java）、Spring AI、LangChain/LangGraph、Eino | `tencentcloud-agentobs-sdk-*` |
| 本机 Agent | CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、OpenCode、MiMo Code、OpenClaw、Pi Coding Agent、Hermes Agent 等 | onesuite-pilot 用户级服务 + Hook/插件 |
| DSH | DeepSeek Harness CLI | npm 插件 `tencentcloud-agentobs-sdk-dsh` 直传 |

## 3. 安装

1. 从 SkillHub 安装：`https://skillhub.cn/skills/tencentcloud-agentobs-skill`。
2. 或将仓库放到客户端的 Skill 目录（如 `~/.workbuddy/skills/tencentcloud-agentobs-skill`）。
3. 在对话中直接描述需求，例如：

```text
帮我把这个 LangChain 项目接入腾讯云 Agent 可观测，地域广州。
```

```text
分析当前 Agent 最近一小时的错误、慢 Trace 和 Token 消耗。
```

## 4. 运行依赖

| 依赖 | 要求 |
|---|---|
| Skill 自身 | Python 3.9+；调用 CLS API 时按需安装 `tencentcloud-sdk-python-common`、`-cls`、`-sts` |
| Langfuse | Python：`langfuse==3.15.0`；Node：`@langfuse/*@6.1.1` |
| Java SDK | JDK 17+ |
| Eino | Go 1.23+，Eino v0.9.x |
| DSH | Node.js 22+ |

## 5. 凭证配置

- 使用只授予 CLS 必要权限的 CAM 子账号 SecretId/SecretKey，不在聊天中发送。
- 桌面 Agent 统一使用 Skill 专属凭证文件 `<Skill目录>/.credentials/credentials.env`，只允许两项：

```dotenv
TENCENTCLOUD_SECRET_ID=<SecretId>
TENCENTCLOUD_SECRET_KEY=<SecretKey>
```

- macOS/Linux 权限 `0600` 或 `0400`；Windows 用 ACL 限定当前用户、SYSTEM、Administrators。
- 只有用户明确使用临时密钥时才要求 `TENCENTCLOUD_TOKEN`。

## 6. 使用流程（用户视角）

| 步骤 | Skill 做什么 | 用户做什么 |
|---|---|---|
| 1. 目标识别 | 判断任务模式、接入对象、Region，只返回下一步 | 无需操作 |
| 2. 已有接入检查 | 诊断本机已有接入 | 若 Region 冲突，选择验证或迁移 |
| 3. 凭证与环境 | 检查凭证与环境 | 凭证缺失时创建凭证文件 |
| 4. CLS 资源计划 | 展示应用名、日志集、复用/创建动作 | 确认执行 |
| 5. 本机接入 | 按接入方式执行安装/插桩 | 执行安装脚本并输入密钥 |
| 6. 等待测试 | 报告「配置已完成，Trace 尚未验证」 | 新建会话产生真实调用 |
| 7. Trace 验证 | 校验 Topic、结构、身份、时间 | 无需操作 |
| 8. 收口 | 输出结果卡片和控制台链接 | 继续提问分析需求 |

## 7. 结果状态

| 状态 | 含义 |
|---|---|
| 资源就绪 | 日志集、应用、Topic 已复用或创建 |
| 配置完成 | SDK 插桩、Hook、插件、配置已写入 |
| Trace 到达 | SearchLog 查到本次 Trace |
| 已验证 | 结构、身份、Topic、时间全部通过 |

Trace 到达但缺少 model、token、session 等字段时返回「部分验证」，并列出缺失字段。
