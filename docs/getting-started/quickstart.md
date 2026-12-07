# 快速接入

> 说明如何根据自己的场景选择接入方式，并给出每种方式的最小接入步骤。适合第一次接入 AgentObs 的开发者。

## 核心结论

1. 接入方式按对象分五类：本机 Coding Agent 走 **onesuite-pilot**；DeepSeek Harness 走 **DSH 插件**；Python 框架与模型 SDK 优先走 **Python 探针**，其余走 **框架 SDK**；已用 Langfuse 埋点的应用走 **Langfuse SDK + OTLP 直传**；云产品走 **云产品侧投递**。
2. 所有接入都需要先创建「应用」，取得 Trace 日志主题；上报所需最小权限为目标主题的 `cls:pushLog`。
3. 接入完成的标准不是「安装成功」，而是**在控制台查到一条结构完整的 Trace**。
4. 短生命周期进程退出前必须调用 `shutdown()` / `flush()`，否则最后一批数据会丢失。

未接入时可先访问 [AgentObs Demo 环境](https://clsdemo.qcloud.com/cls/agent/observe) 预览仪表盘、调用链与会话（演示数据，不支持写入与配置修改）。

## 1. 怎么选

按以下顺序判断，命中即停：

1. 要观测的是 CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、OpenCode 等本机编码 Agent → onesuite-pilot。
2. 是 DeepSeek Harness（DSH）→ DSH 插件（不要同时让 onesuite-pilot 采集 DSH，否则重复）。
3. 自研 Python 应用，使用 OpenAI SDK、OpenAI Agents SDK、Anthropic SDK、LangChain/LangGraph、AgentScope、LiteLLM、Google ADK、Claude Agent SDK 或 MCP 之一 → 优先 Python 探针（无侵入）。
4. 自研 Java / Go 应用，使用 AgentScope、Spring AI、Eino 或 trpc-agent-go → 对应框架 SDK。
5. 代码中已有 Langfuse 埋点，或使用其他框架/自研应用 → Langfuse SDK 通过 OTLP 上报。
6. 数据来自 AI 网关、ClawPro、模型路由 CMR 或 TokenHub → 云产品侧开启投递或可观测。

### 总对照表

| 接入方式 | 适用对象 | 安装方式 | 凭证 | 匿名写入 | STS | 地域/内网变量 |
|---|---|---|---|---|---|---|
| onesuite-pilot | 本机编码 Agent | `installer.sh` / `installer.ps1` | SecretId/SecretKey | ✅ `--cls-uin` | ❌ | `--cls-endpoint` |
| onesuite-pilot（容器） | TKE 容器环境的编码 Agent | 控制台生成容器安装配置 | SecretId/SecretKey | ❌ | ❌ | `--cls-endpoint` |
| DSH 插件 | DeepSeek Harness CLI | `dsh plugin add tencentcloud-agentobs-sdk-dsh` | SecretId/SecretKey | ✅ `CLS_UIN` | ❌ | `CLS_ENDPOINT` |
| Python 探针 | Python 框架与模型 SDK | `pip install tencentcloud-agentobs-python-agent` | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_REGION` / `CLS_NETWORK` |
| AgentScope Python | AgentScope v1/v2 | `pip install tencentcloud-agentobs-sdk-agentscope` | SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| AgentScope Java | AgentScope Java 2.x | Maven/Gradle 依赖 | SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| OpenAI Agents SDK | OpenAI Agents SDK（Python） | `pip install tencentcloud-agentobs-sdk-openai-agent` | SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| LangChain / LangGraph | LangChain、LangGraph | `pip install tencentcloud-agentobs-sdk-langchain` | SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| Spring AI | Spring AI 1.0.x/2.0.x | Maven/Gradle 依赖 | SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| Eino | CloudWeGo Eino v0.9.x（Go） | `go get` + Handler | SecretId/SecretKey（`TENCENTCLOUD_SECRET_ID/KEY`） | ❌ | ❌ | `CLS_DEFAULT_REGION` |
| trpc-agent-go | trpc-agent-go（Go） | `go get` + Exporter | SecretId/SecretKey（`TENCENTCLOUD_SECRET_ID/KEY`） | ❌ | ❌ | `CLS_REGION` |
| Langfuse SDK | 已用 Langfuse 埋点的应用 | OTel OTLP/HTTP Exporter | SecretId/SecretKey 或 STS | ❌ | ✅ | `CLS_DEFAULT_REGION` 拼 URL |
| 云产品投递 | AI 网关 / ClawPro / 模型路由 CMR / TokenHub | 云产品控制台开启 | 云产品侧授权 | — | — | 云产品控制台配置 |

### 场景 → 接入方式

先在表中找到接入对象，再选择对应方式。同一框架若同时支持 Python 探针（无侵入）和 SDK，优先使用 Python 探针。

| 场景 | 接入对象 | 接入方式与文档 |
|---|---|---|
| AI Agent | CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、OpenCode、MiMo Code、OpenClaw、Pi Coding Agent、Hermes Agent 等 | 主机环境或容器环境：`../integrations/onesuite-pilot.md` |
| AI Agent | DeepSeek Harness | DSH 插件 `../integrations/deepseek-harness.md`；或 onesuite-pilot `../integrations/onesuite-pilot.md` |
| Python | OpenAI Agents SDK、LangChain/LangGraph、AgentScope、Google ADK、Claude Agent SDK；OpenAI SDK、Anthropic SDK、LiteLLM；MCP | 优先 Python 探针 `../integrations/python-agent.md`；SDK 见 `../integrations/frameworks-sdk.md` |
| Java | Spring AI、AgentScope | 框架 SDK `../integrations/frameworks-sdk.md` |
| Go | Eino、trpc-agent-go | `../integrations/eino-sdk.md` / `../integrations/trpc-agent-go.md` |
| 其他 | 其他框架、自研应用，或已有 Langfuse 埋点 | Langfuse SDK `../integrations/langfuse-sdk.md` |
| 云产品 | AI 网关、ClawPro、模型路由 CMR、TokenHub | `../integrations/cloud-gateways.md` |

### 接入方式对比

| 能力或环境 | onesuite-pilot | Python 探针 | SDK 与插件 | Langfuse SDK |
|---|---|---|---|---|
| 接入操作 | 执行一条安装命令，不改应用代码 | 安装探针并配置环境变量，不改业务代码 | 安装依赖并新增初始化代码 | 复用 Langfuse 埋点，把 Exporter 指向 AgentObs |
| 支持环境 | macOS、Linux、Windows 主机；TKE 容器 | Linux、macOS | 取决于应用运行环境 | 取决于应用运行环境 |
| Skill 自动接入 | 支持（主机环境） | 支持 | 支持 | 支持 |
| 升级影响 | 主机环境可按需自动升级；容器需重启或重建镜像 | 更新探针后重启应用 | 更新依赖包后重启应用 | 更新依赖包后重启应用 |

## 2. 前置：创建应用

1. 进入 [Agent 可观测控制台](https://console.cloud.tencent.com/cls/agent/observe)（腾讯云控制台 → 应用中心 →「Agent 可观测」）。
2. 创建应用：填写应用名称、地域、日志集。
3. 系统自动创建 Trace 日志主题并初始化索引，在「快速接入」中查看接入指引。

## 3. onesuite-pilot（本机编码 Agent）

1. 在控制台选择要接入的 Agent 工具，生成安装命令。
2. 执行 `installer.sh`（macOS/Linux）或 `installer.ps1`（Windows），通过环境变量或参数传入凭证。
3. **完全重启 IDE / CLI**（Claude Code 需新开终端），新建会话发两条消息。
4. 等待约 1 分钟后执行 `onesuite-pilot status` 确认「上报正常」，异常时执行 `onesuite-pilot doctor`。

> `--agents` 必须写 `agents.d` 中的 id（如 `codebuddy`、`claude-code`、`pi-coding-agent`），填错不报错但不会启用。

容器（TKE）环境请在控制台生成对应的容器安装配置，按提示部署到集群；升级需重启容器或重建镜像。详细说明见 [`docs/integrations/onesuite-pilot.md`](../integrations/onesuite-pilot.md)。

## 4. 框架 SDK（以 LangChain 为例）

```bash
pip install tencentcloud-agentobs-sdk-langchain
```

```python
import os
os.environ["CLS_SECRET_ID"] = "<SecretId>"
os.environ["CLS_SECRET_KEY"] = "<SecretKey>"
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

from tencentcloud_agentobs_sdk_langchain import setup
setup()
# 之后正常使用 LangChain / LangGraph
```

详细说明见 [`docs/integrations/frameworks-sdk.md`](../integrations/frameworks-sdk.md)。

可运行 ReAct 示例见 [`examples/python/langchain`](../../examples/python/langchain)。

## 5. Python 探针（无侵入）

Python 应用优先使用探针，无需修改业务代码：

```bash
pip install tencentcloud-agentobs-python-agent
export CLS_REGION=ap-guangzhou
export CLS_API_KEY='<ApiKey>'
export CLS_TRACE_TOPIC_ID='<TopicId>'
agentobs-instrument python app.py
```

详细说明见 [`docs/integrations/python-agent.md`](../integrations/python-agent.md)。

可运行 LangGraph ReAct 示例见 [`examples/python/python-agent`](../../examples/python/python-agent)。

## 6. Langfuse SDK（OTLP 直传）

1. 新建 instrumentation 文件，在业务入口**第一行**引入。
2. 配置 `.env`：`TENCENTCLOUD_SECRET_ID`、`TENCENTCLOUD_SECRET_KEY`、`CLS_DEFAULT_REGION`、Trace 主题。
3. OTLP/HTTP Exporter 指向 `https://{region}.cls.tencentcs.com/v1/traces`。
4. 退出前调用 `langfuse.shutdown()`（Python）或 `await sdk.shutdown()`（Node）。

详细说明见 [`docs/integrations/langfuse-sdk.md`](../integrations/langfuse-sdk.md)。

可运行直传示例见 [`examples/python/langfuse`](../../examples/python/langfuse)。

## 7. DeepSeek Harness 插件

DSH 有两条路径，二选一，不要同时启用，否则同一次任务会产生重复 Trace：

1. **DSH 插件（推荐）**：直接在 DSH CLI 安装插件。
2. **onesuite-pilot**：若已用 onesuite-pilot 采集本机 Agent，可让采集器顺带采集 DSH，无需单独装插件。

DSH 插件最小接入：

```bash
dsh plugin --profile web add tencentcloud-agentobs-sdk-dsh
```

```bash
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_SECRET_ID='<SecretId>'
export CLS_SECRET_KEY='<SecretKey>'
```

安装后重启 DSH，确认日志出现 `[cls-dsh] loaded`。详细说明见 [`docs/integrations/deepseek-harness.md`](../integrations/deepseek-harness.md)。

## 8. 验证上报

在应用内「调用链」查看最新 Trace，或在 Trace 主题检索分析中执行：

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

按模型统计平均耗时：

```sql
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model, AVG(duration) / 1000000 AS avg_ms GROUP BY model
```

### 8.1 本地校验结构（推荐）

如果已经从控制台或 SearchLog 导出 Span JSON，可直接校验父子关系与类型必填属性：

```bash
pip install jsonschema
python scripts/validate-trace.py trace-export.json
```

输出 `PASS` 才说明这条 Trace 结构完整；`ERROR` 会指出具体 `spanID` 和字段。完整链路样例见 [`examples/traces/full-trace.json`](../../examples/traces/full-trace.json)。

## 9. 凭证与权限

所有接入方式写入日志主题都只需要 `cls:pushLog`，建议使用只授权目标主题的 CAM 子账号密钥。详见 [`docs/getting-started/auth-and-access.md`](auth-and-access.md)。

## 10. 云产品接入

AI 网关、ClawPro、模型路由 CMR、TokenHub 在各自控制台开启投递或可观测，无需安装 SDK 或修改业务代码：

- AI 网关：实例详情 → 数据观测 → 调用链与会话。
- ClawPro：管控端 → 运维观测 / 会话管理 / Tokens 监控。
- 模型路由 CMR：实例详情 → 可观测。
- TokenHub：平台管理 → 平台配置 → 系统配置 → 日志采集。

详细步骤与排查口径见 [`docs/integrations/cloud-gateways.md`](../integrations/cloud-gateways.md)。

## 注意事项

- 已有 Langfuse 埋点可直接把 OTLP Exporter 指向 AgentObs，无需部署 Langfuse Server，也不要发往 Langfuse Cloud。
- 可组合接入：本机 Agent 与自研应用可分别通过采集器、Python 探针或 SDK 接入，数据汇总到同一应用统一查看。
- 同一实例不要启用多条上报路径：onesuite-pilot 与 DSH 插件、Python 探针与 SDK 同时启用并写同一主题，会造成重复 Trace。
- 除 Langfuse SDK 外，其余方式上报的 Trace 数据遵循同一套语义规范。
