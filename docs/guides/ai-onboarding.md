# AI 接入工作流

> 写给「正在帮用户把应用接入 Agent 可观测」的 AI 编程助手。按本页 6 步执行：识别场景 → 选接入方式 → 收集三个值 → 写配置 → 运行 → 验证。每一步都写明要问用户什么、读哪份文档、怎样算完成。

## 核心结论

1. 如果你所在的客户端支持 Skill，优先让用户安装 [Agent 可观测 Skill](../integrations/agentobs-skill.md)（`https://skillhub.cn/skills/tencentcloud-agentobs-skill`），它能自动完成接入和验证；否则按本页手动执行。
2. 接入只需要三个值：**地域**、**Trace 主题 ID**、**凭证**（推荐 API Key）。缺任何一个都不会上报，而且应用照常启动、不报错。
3. **不要让用户把密钥粘贴到对话里。** 让用户自己写入环境变量或 `.env` 文件，或在本地终端运行 `get_credentials.py`。
4. 不同接入方式的变量名不同，**不要跨方式照抄变量名**（例如探针用 `CLS_TRACE_TOPIC_ID`，SDK 用 `CLS_TOPIC_ID`）。
5. 安装成功不等于接入完成。只有在控制台或检索中查到本次运行产生的 Trace，才算完成。

## 第 1 步：识别场景

先读项目，不要先问用户。按顺序检查：

| 检查 | 怎么判断 |
|---|---|
| 要观测的是本机编码 Agent 吗 | 用户说的是 CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、OpenCode 等工具本身，而不是自己写的代码 |
| 项目语言 | `requirements.txt` / `pyproject.toml` → Python；`pom.xml` / `build.gradle` → Java；`go.mod` → Go；`package.json` → Node.js |
| 使用的框架 | 依赖中是否有 `openai`、`openai-agents`、`langchain` / `langgraph`、`agentscope`、`litellm`、`google-adk`、`anthropic`、`claude-agent-sdk`、`spring-ai`、`cloudwego/eino`、`trpc-agent-go`、`langfuse` |
| 运行环境 | 操作系统（Python 探针不支持 Windows）、Python 版本（探针需 3.10+）、是否在容器内 |
| 是否已有接入 | 代码里是否已调用 `tencentcloud_agentobs_*` 的 `setup()`，启动命令是否已有 `agentobs-instrument`，本机是否已安装 `onesuite-pilot` |

读不出来时，只问一个问题：「你要观测的是哪个程序？它用什么语言和框架写的？」

## 第 2 步：选接入方式

命中第一条即停：

| 场景 | 接入方式 | 详细文档 | 可参照的示例 |
|---|---|---|---|
| 本机编码 Agent | onesuite-pilot | [`onesuite-pilot.md`](../integrations/onesuite-pilot.md) | [`examples/agent-tools`](../../examples/agent-tools) |
| DeepSeek Harness | DSH 插件 | [`deepseek-harness.md`](../integrations/deepseek-harness.md) | — |
| Python + 探针支持的框架或模型 SDK，Linux/macOS，Python 3.10+ | Python 探针 | [`python-agent.md`](../integrations/python-agent.md) | [`python/python-agent`](../../examples/python/python-agent)、[`python/openai-sdk`](../../examples/python/openai-sdk) |
| Python，但不能用探针（如 Windows、Python 3.9） | 框架 SDK | [`frameworks-sdk.md`](../integrations/frameworks-sdk.md) | [`python/langchain`](../../examples/python/langchain)、[`python/openai-agents`](../../examples/python/openai-agents) |
| Java（Spring AI / AgentScope） | 框架 SDK | [`spring-ai-sdk.md`](../integrations/spring-ai-sdk.md)、[`agentscope-sdk.md`](../integrations/agentscope-sdk.md) | [`java/spring-ai`](../../examples/java/spring-ai) |
| Go（Eino） | Eino SDK | [`eino-sdk.md`](../integrations/eino-sdk.md) | [`go/eino`](../../examples/go/eino) |
| Go（trpc-agent-go） | OTLP 直传 | [`trpc-agent-go.md`](../integrations/trpc-agent-go.md) | [`go/trpc-agent-go`](../../examples/go/trpc-agent-go) |
| 已有 Langfuse 埋点，或其他框架 | Langfuse SDK + OTLP | [`langfuse-sdk.md`](../integrations/langfuse-sdk.md) | [`python/langfuse`](../../examples/python/langfuse) |

同一个进程只选一种方式。探针和框架 SDK 同时启用，或 onesuite-pilot 和 DSH 插件同时启用，都会产生重复 Trace。

## 第 3 步：收集三个值

| 值 | 向用户怎么要 | 用户从哪里拿 |
|---|---|---|
| 地域 | 「应用建在哪个地域？例如 `ap-guangzhou`」 | 在 [控制台](https://console.cloud.tencent.com/cls/agent/observe) 创建应用时选择的地域 |
| Trace 主题 ID | 「请把应用『快速接入』页里的 Trace 主题 ID 写进配置」 | 应用「快速接入」页；或日志主题列表中名为 `{应用名称}-trace-topic` 的主题。格式是 UUID，**不是 `agent-app-` 开头的应用 ID** |
| API Key | 「请创建一个 API Key，写入环境变量 `CLS_API_KEY`，不要发给我」 | 在 [API Explorer](https://console.cloud.tencent.com/api/explorer?Product=cls&Version=2020-10-16&Action=CreateApiKey) 调用 `CreateApiKey`，`ApplicationId` 填应用 ID，见 [`api-key.md`](../api/api-key.md) |

用户还没有应用时，让用户先在控制台创建应用。用户有云 API 密钥时，可以让他在本地终端运行脚本，一次拿齐三个值：

```bash
cd examples/python/agent-application && pip install -r requirements.txt
export TENCENTCLOUD_SECRET_ID=<SecretId> TENCENTCLOUD_SECRET_KEY=<SecretKey> TENCENTCLOUD_REGION=ap-guangzhou
AGENTOBS_APPLICATION_NAME=my-agent-app python get_credentials.py > agentobs.env && source agentobs.env
```

没有 API Key 时，可以改用 SecretId/SecretKey（[API 密钥管理](https://console.cloud.tencent.com/cam/capi)），需要对目标主题有 `cls:pushLog` 权限，见 [`auth-and-access.md`](../getting-started/auth-and-access.md)。

## 第 4 步：写配置

按接入方式使用对应的变量名：

| 接入方式 | 地域 / 接入点 | 主题 | 凭证 | 其他 |
|---|---|---|---|---|
| Python 探针 | `CLS_REGION=ap-guangzhou` | `CLS_TRACE_TOPIC_ID` | `CLS_API_KEY` | `OTEL_SERVICE_NAME`（推荐，用于筛选） |
| Python / Java 框架 SDK、DSH、Pi | `CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com` | `CLS_TOPIC_ID` | `CLS_API_KEY` | — |
| Eino | `CLS_DEFAULT_REGION=ap-guangzhou` | `CLS_TOPIC_ID` | `CLS_API_KEY` | — |
| Langfuse + OTLP | `CLS_DEFAULT_REGION=ap-guangzhou` | `CLS_TOPIC_ID` | `CLS_API_KEY`（请求头 `x-cls-apikey`） | — |
| trpc-agent-go | `CLS_REGION` | `CLS_TOPIC_ID`（Langfuse 语义用 `CLS_LANGFUSE_TOPIC_ID`） | `TENCENTCLOUD_SECRET_ID` / `TENCENTCLOUD_SECRET_KEY`（不支持 API Key） | — |
| onesuite-pilot | `--cls-endpoint 'ap-guangzhou.cls.tencentcs.com'` | `--cls-topic-id` | `--cls-api-key` | 不读环境变量，用安装参数传入 |

写配置时：

- 只在 `.env` 或启动脚本中引用变量，不要把真实值写进代码；`.env` 要加入 `.gitignore`。
- 框架 SDK 的 `setup()` 必须在创建 Agent / 模型客户端之前调用。
- 短生命周期进程（脚本、CLI、任务）退出前调用 `shutdown()` / `flush()`；Python 探针会在退出时自动发送。

## 第 5 步：运行

| 接入方式 | 怎么运行 | 启动后应看到 |
|---|---|---|
| Python 探针 | 原启动命令前加 `agentobs-instrument`，如 `agentobs-instrument python app.py` | 没有 `AgentObs: not started` 警告，也没有 `Failed to export` 错误 |
| 框架 SDK | 正常启动应用 | 日志中没有导出失败 |
| onesuite-pilot | 安装后**完全重启** IDE / CLI，新建会话发两条消息 | 约 1 分钟后 `onesuite-pilot status` 显示上报正常 |
| DSH 插件 | 重启 DSH | 日志出现 `[cls-dsh] loaded` |

运行时必须让 Agent 真正执行一次任务：至少一次模型调用，最好再触发一次工具调用。

## 第 6 步：验证

1. 等待约 10 秒（onesuite-pilot 约 1 分钟）。
2. 让用户打开 [控制台](https://console.cloud.tencent.com/cls/agent/observe) → 应用 →「调用链」，按应用名（`service.name`）和最近 15 分钟筛选。
3. 或在 Trace 主题的检索分析中执行：

```sql
* | SELECT traceID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

4. 检查调用树（按 `attribute` 中的 `gen_ai.span.kind`）：应有 `agent` → `chat`，触发工具时还有 `tool`；Span 名形如 `invoke_agent {agentName}`、`execute_tool {toolName}`。只直接调用模型 SDK 时，只有 `chat` 属正常。
5. 结构有疑问时，导出 Span JSON，运行 `python scripts/validate-trace.py trace-export.json`，结果为 `PASS` 才说明结构完整。

验证失败时，按现象查：

| 现象 | 原因与处理 |
|---|---|
| `AgentObs: not started, CLS configuration incomplete: ...` | 提示里列出了缺失的变量，逐个补齐 |
| 上报返回 `401` | 凭证无效或没有目标主题的写权限 |
| 上报返回 `404` | 主题 ID 不存在、与地域不匹配，或凭证无效；先核对主题 ID 和地域 |
| `topic not found` / `TopicNotExist` | 接入点的地域与主题地域不一致 |
| 没有报错但控制台没数据 | 填成了应用 ID、时间范围或应用名筛选不对、进程退出前没 flush、onesuite-pilot 没重启 |
| 只有 `chat`，没有 Agent 层 | 直接调用模型 SDK 时属正常；用了框架但缺 Agent 层时，检查框架版本是否在支持范围内 |

更多问题见 [`troubleshooting.md`](troubleshooting.md)。

## 向用户汇报

完成后按这个格式告诉用户，并区分「已验证」和「未验证」：

```text
接入方式：Python 探针（tencentcloud-agentobs-python-agent 0.1.0b5）
改动：requirements.txt 增加探针；启动命令改为 agentobs-instrument python app.py；.env 增加 3 个变量（未提交）
验证：已在控制台查到 Trace（应用名 my-agent-app，含 invoke_agent / chat / execute_tool）  ← 或「未验证：需要你运行一次任务后查看」
下一步：在控制台「会话」「仪表盘」查看；敏感数据可设置 OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=NO_CONTENT
```

## 不要做的事

- 不要在对话、代码、提交记录或日志中写入真实的 API Key、SecretId/SecretKey。
- 不要在 [Demo 环境](https://clsdemo.qcloud.com/cls/agent/observe) 做接入验证，它是只读演示数据。
- 不要编造字段名、版本号或接入方式；以 [`trace-span-spec.md`](../data-specs/trace-span-spec.md) 和各接入页为准。
- 不要只因为「安装成功」或「没有报错」就告诉用户接入完成。
