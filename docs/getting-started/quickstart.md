# 快速接入

> 说明如何根据自己的场景选择接入方式，并给出每种方式的最小接入步骤。适合第一次接入 AgentObs 的开发者。

## 核心结论

1. 接入方式按对象分五类：本机 Coding Agent 走 **onesuite-pilot**；DeepSeek Harness 走 **DSH 插件**；Python 框架与模型 SDK 优先走 **Python 探针**，其余走 **框架 SDK**；已用 Langfuse 埋点的应用走 **Langfuse SDK + OTLP 直传**；云产品走 **云产品侧投递**。
2. 所有接入都需要先创建「应用」，取得 Trace 日志主题；上报所需最小权限为目标主题的 `cls:pushLog`。凭证优先用 **API Key**（`CLS_API_KEY`）：onesuite-pilot、Python 探针、6 个框架 SDK、DSH、Pi 与 Langfuse 均支持，且优先级高于 SecretId/SecretKey。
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
| onesuite-pilot | 本机编码 Agent | `installer.sh` / `installer.ps1`（v1.2.12） | API Key 或 SecretId/SecretKey | ✅ `--cls-uin` | ❌ | `--cls-endpoint` |
| onesuite-pilot（容器） | TKE 容器环境的编码 Agent | 控制台生成容器安装配置 | API Key 或 SecretId/SecretKey | ✅ `--cls-uin` | ❌ | `--cls-endpoint` |
| DSH 插件 | DeepSeek Harness CLI | `dsh plugin add tencentcloud-agentobs-sdk-dsh`（0.1.1） | API Key 或 SecretId/SecretKey | ✅ `CLS_UIN` | ❌ | `CLS_ENDPOINT` |
| Python 探针 | Python 框架与模型 SDK | `pip install tencentcloud-agentobs-python-agent` | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_REGION` / `CLS_NETWORK` |
| AgentScope Python | AgentScope v1/v2 | `pip install tencentcloud-agentobs-sdk-agentscope`（0.1.6） | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| AgentScope Java | AgentScope Java 2.x | Maven/Gradle 依赖（0.0.6） | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| OpenAI Agents SDK | OpenAI Agents SDK（Python） | `pip install tencentcloud-agentobs-sdk-openai-agent`（0.0.3） | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| LangChain / LangGraph | LangChain、LangGraph、Deep Agents | `pip install tencentcloud-agentobs-sdk-langchain`（0.0.4） | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| Spring AI | Spring AI 1.0.x/2.0.x | Maven/Gradle 依赖（1.0.2） | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_ENDPOINT` |
| Eino | CloudWeGo Eino v0.9.x（Go） | `go get` + Handler（0.1.1） | API Key 或 SecretId/SecretKey | ❌ | ❌ | `CLS_DEFAULT_REGION` |
| Pi SDK | Pi Coding Agent 插件（Node.js） | `npm install tencentcloud-agentobs-sdk-pi`（0.1.1） | API Key 或 SecretId/SecretKey | ✅ `CLS_UIN` | ❌ | `CLS_ENDPOINT` |
| trpc-agent-go | trpc-agent-go（Go） | `go get` + Exporter | SecretId/SecretKey（`TENCENTCLOUD_SECRET_ID/KEY`） | ❌ | ❌ | `CLS_REGION` |
| Langfuse SDK | 已用 Langfuse 埋点的应用 | OTel OTLP/HTTP Exporter | API Key、SecretId/SecretKey 或 STS | ❌ | ✅ | `CLS_DEFAULT_REGION` 拼 URL |
| 云产品投递 | AI 网关 / ClawPro / 模型路由 CMR / TokenHub | 云产品控制台开启 | 云产品侧授权 | — | — | 云产品控制台配置 |

### 场景 → 接入方式

先在表中找到接入对象，再选择对应方式。同一框架若同时支持 Python 探针（无侵入）和 SDK，优先使用 Python 探针。

| 场景 | 接入对象 | 接入方式与文档 |
|---|---|---|
| AI Agent | CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、OpenCode、MiMo Code、OpenClaw、Pi Coding Agent、Hermes Agent 等 | 主机环境或容器环境：`../integrations/onesuite-pilot.md` |
| AI Agent | DeepSeek Harness | DSH 插件 `../integrations/deepseek-harness.md`；或 onesuite-pilot `../integrations/onesuite-pilot.md` |
| Python | OpenAI Agents SDK、LangChain/LangGraph/Deep Agents、AgentScope、Google ADK、Claude Agent SDK；OpenAI SDK、Anthropic SDK、LiteLLM；MCP | 优先 Python 探针 `../integrations/python-agent.md`；SDK 见 `../integrations/frameworks-sdk.md` |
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

## 2. 前置：创建应用并准备三个值

所有接入方式都需要这三个值，先准备好再进入后面的章节：

| 值 | 示例 | 从哪里拿 |
|---|---|---|
| 地域 | `ap-guangzhou` | 创建应用时选择的地域；接入点为 `<地域>.cls.tencentcs.com`（云内网为 `<地域>.cls.tencentyun.com`） |
| Trace 主题 ID | `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` | 应用的「快速接入」页；或在日志主题列表中找名称为 `{应用名称}-trace-topic` 的主题，复制其 ID。**填主题 ID，不要填应用 ID（`agent-app-...`）** |
| API Key | `cls_ik_...` | 调用 `CreateApiKey` 为该应用创建，见 [`docs/api/api-key.md`](../api/api-key.md)；也可改用 SecretId/SecretKey（[API 密钥管理](https://console.cloud.tencent.com/cam/capi)） |

操作步骤：

1. 进入 [Agent 可观测控制台](https://console.cloud.tencent.com/cls/agent/observe)（CLS 控制台 →「Agent 可观测」）。
2. 创建应用：填写应用名称、地域、日志集。系统自动创建 Trace 日志主题并初始化索引。
3. 在应用「快速接入」页复制 Trace 主题 ID，并查看对应接入方式的指引。
4. 创建 API Key：在 [API Explorer](https://console.cloud.tencent.com/api/explorer?Product=cls&Version=2020-10-16&Action=CreateApiKey) 调用 `CreateApiKey`，参数 `ApplicationId` 填应用 ID。返回的完整 API Key 只显示这一次，请立即保存。

也可以用脚本一次拿齐三个值（查找或创建应用 → 取 Trace 主题 → 创建 API Key，输出可直接 `export` 的变量）：

```bash
cd examples/python/agent-application && pip install -r requirements.txt
export TENCENTCLOUD_SECRET_ID=<SecretId> TENCENTCLOUD_SECRET_KEY=<SecretKey> TENCENTCLOUD_REGION=ap-guangzhou
AGENTOBS_APPLICATION_NAME=my-agent-app python get_credentials.py > agentobs.env && source agentobs.env
```

不同接入方式的变量名不同（`CLS_REGION` / `CLS_ENDPOINT` / `CLS_DEFAULT_REGION`，`CLS_TRACE_TOPIC_ID` / `CLS_TOPIC_ID`），对照见第 9 节表格。

## 3. onesuite-pilot（本机编码 Agent）

1. 在控制台选择要接入的 Agent 工具，生成安装命令。
2. 执行 `installer.sh`（macOS/Linux）或 `installer.ps1`（Windows），通过环境变量或参数传入凭证。
3. **完全重启 IDE / CLI**（Claude Code 需新开终端），新建会话发两条消息。
4. 等待约 1 分钟后执行 `onesuite-pilot status` 确认「上报正常」，异常时执行 `onesuite-pilot doctor`。

```bash
curl -fsSL https://onesuite-pilot-1254077820.cos.ap-shanghai.myqcloud.com/onesuite-pilot/installer.sh | bash -s -- install \
  --cls-endpoint '<region>.cls.tencentcs.com' \
  --cls-topic-id '<TopicId>' \
  --cls-api-key  '<ApiKey>'
```

Windows 用 `-ClsApiKey`；也可改用 `--cls-secret-id` / `--cls-secret-key`，或 `--cls-uin` 匿名写入。多种凭证同时传入时按 `API Key > SecretId/SecretKey > UIN` 生效。

> `--agents` 可选：不填时自动接入本机探测到的所有 Agent；只想接入部分 Agent 时，用逗号分隔填写 `agents.d` 中的 id（如 `--agents 'claude-code,codex'`）。id 填错不报错但该 Agent 不会启用。完整取值表见 [`docs/integrations/onesuite-pilot.md`](../integrations/onesuite-pilot.md)。

容器（TKE）环境请在控制台生成对应的容器安装配置，按提示部署到集群；升级需重启容器或重建镜像。详细说明见 [`docs/integrations/onesuite-pilot.md`](../integrations/onesuite-pilot.md)。

## 4. 框架 SDK（以 LangChain 为例）

```bash
pip install tencentcloud-agentobs-sdk-langchain
```

```python
import os
os.environ["CLS_API_KEY"] = "<ApiKey>"          # 推荐；设置后忽略 SecretId/SecretKey
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

from tencentcloud_agentobs_sdk_langchain import setup
setup()
# 之后正常使用 LangChain / LangGraph
```

没有 API Key 时可改用长期密钥，变量为 `CLS_SECRET_ID` / `CLS_SECRET_KEY`；API Key 与密钥同时存在时以 API Key 为准。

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
2. 配置 `.env`：`CLS_DEFAULT_REGION`、`CLS_TOPIC_ID`，以及凭证——推荐 `CLS_API_KEY`；也可用 `TENCENTCLOUD_SECRET_ID` / `TENCENTCLOUD_SECRET_KEY`（STS 再加 `TENCENTCLOUD_TOKEN`）。优先级 API Key > 长期密钥 > STS。
3. OTLP/HTTP Exporter 指向 `https://{region}.cls.tencentcs.com/v1/traces`，请求头带 `topic_id`；API Key 用 `x-cls-apikey: <ApiKey>`，密钥用 HTTP Basic。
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
export CLS_API_KEY='<ApiKey>'   # 推荐；或改用 CLS_SECRET_ID / CLS_SECRET_KEY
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

## 9. API Key 接入

API Key 是推荐的长期凭证：绑定到单个应用，通过 `CreateApiKey` 创建（见第 2 节与 [`docs/api/api-key.md`](../api/api-key.md)），泄露后可单独禁用或删除，不影响其他资源。以下接入方式支持 `CLS_API_KEY`，并优先于 SecretId/SecretKey。

| 接入方式 | 当前版本 | 认证变量 | 主题 / 地域变量 |
|---|---|---|---|
| Python 探针 | `tencentcloud-agentobs-python-agent` 0.1.0b5 | `CLS_API_KEY` | `CLS_TRACE_TOPIC_ID` / `CLS_REGION` |
| LangChain / LangGraph | `tencentcloud-agentobs-sdk-langchain` 0.0.4 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| OpenAI Agents SDK | `tencentcloud-agentobs-sdk-openai-agent` 0.0.3 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| AgentScope Python | `tencentcloud-agentobs-sdk-agentscope` 0.1.6 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| AgentScope Java | `tencentcloud-agentobs-sdk-agentscope-java` 0.0.6 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| Spring AI | `tencentcloud-agentobs-sdk-springai-java` 1.0.2 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| Eino | `tencentcloud-agentobs-sdk-eino-go` v0.1.1 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_DEFAULT_REGION` |
| DSH 插件 | `tencentcloud-agentobs-sdk-dsh` 0.1.1 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| Pi SDK | `tencentcloud-agentobs-sdk-pi` 0.1.1 | `CLS_API_KEY` | `CLS_TOPIC_ID` / `CLS_ENDPOINT` |
| onesuite-pilot | v1.2.12 | 安装参数 `--cls-api-key` / `-ClsApiKey` | `--cls-topic-id` / `--cls-endpoint` |
| Langfuse SDK（OTLP 直传） | OTel OTLP/HTTP Exporter | `CLS_API_KEY`（请求头 `x-cls-apikey`） | `CLS_TOPIC_ID` / `CLS_DEFAULT_REGION` |

> onesuite-pilot（v1.2.12）不读 `CLS_API_KEY` 环境变量，而是用安装参数 `--cls-api-key` / `-ClsApiKey` 传入，写入配置文件 `flushers.cls.apiKey`，见第 3 节。

### 9.1 Python 探针

```bash
export CLS_REGION=ap-guangzhou
export CLS_API_KEY='<ApiKey>'
export CLS_TRACE_TOPIC_ID='<TopicId>'
agentobs-instrument python app.py
```

### 9.2 Python 框架 SDK

三个 Python SDK 的变量名一致，只换安装包和初始化函数：

```python
import os
os.environ["CLS_API_KEY"] = "<ApiKey>"
os.environ["CLS_ENDPOINT"] = "ap-guangzhou.cls.tencentcs.com"
os.environ["CLS_TOPIC_ID"] = "<TopicId>"

# LangChain / LangGraph
from tencentcloud_agentobs_sdk_langchain import setup
# OpenAI Agents SDK
# from tencentcloud_agentobs_sdk_openai_agent import setup
# AgentScope
# from tencentcloud_agentobs_sdk_agentscope import setup

setup()
```

需要显式传参时，构造 `CLSConfig(api_key=...)`；LangChain 用 `CLSConfig(api_key="<ApiKey>", endpoint=..., topic_id=...)`。

### 9.3 Java SDK

Spring AI 与 AgentScope Java 都从环境变量读 `CLS_API_KEY`，应用启动前设置即可：

```bash
export CLS_API_KEY='<ApiKey>'
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
```

`CLS_API_KEY` 存在时不读取 `CLS_SECRET_ID` / `CLS_SECRET_KEY`。完整依赖与初始化代码见 [`docs/integrations/spring-ai-sdk.md`](../integrations/spring-ai-sdk.md) 和 [`docs/integrations/agentscope-sdk.md`](../integrations/agentscope-sdk.md)。

### 9.4 Go（Eino）

```bash
export CLS_API_KEY='<ApiKey>'
export CLS_DEFAULT_REGION='ap-guangzhou'
export CLS_TOPIC_ID='<TopicId>'
```

也可以在 `agentobs.Config{APIKey: "..."}` 中显式指定；优先级为 `Config.APIKey` > `Config.SecretID/SecretKey` > `CLS_API_KEY` > `TENCENTCLOUD_SECRET_ID/KEY`。

### 9.5 Node.js（DSH 插件 / Pi SDK）

```bash
export CLS_API_KEY='<ApiKey>'
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
```

Pi 仍可用 `CLS_UIN` 匿名写入（主题需开启匿名上传），但推荐 API Key。DSH 与 Pi 不要同时启用，避免重复 Trace。

## 10. 凭证与权限

所有接入方式写入日志主题都只需要 `cls:pushLog`，建议使用只授权目标主题的 CAM 子账号密钥。详见 [`docs/getting-started/auth-and-access.md`](auth-and-access.md)。

## 11. 云产品接入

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
