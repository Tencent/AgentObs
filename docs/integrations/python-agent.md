# Python 探针接入

> Python 探针是无侵入接入方式。安装探针、配置环境变量后，在原启动命令前加 `agentobs-instrument`，即可采集模型调用、工具调用和 Agent 推理轮次，无需修改业务代码。

## 核心结论

1. 支持 Python 3.10–3.14，操作系统为 Linux 或 macOS，暂不支持 Windows。
2. 自动采集环境中已安装且版本受支持的框架；一次安装可覆盖多类框架和模型 SDK。
3. 鉴权支持 API Key 或 SecretId/SecretKey，推荐使用 API Key；`CLS_API_KEY` 优先级高于 SecretId/SecretKey。
4. 必须配置地域、Trace 日志主题 ID 和任一有效凭证；配置不完整时应用仍会启动，但不产生上报。
5. 数据为后台异步批量上报，默认未满一批时最长等待约 5 秒。
6. 接入后默认关闭 OpenAI Agents SDK 向其官方平台上传 Trace 的行为，避免请求和密钥外发。

## 支持范围

| 框架 / SDK | 支持版本 |
|---|---|
| OpenAI SDK | `openai >= 1.26` |
| OpenAI Agents SDK | `openai-agents >= 0.3.3` |
| Anthropic SDK | `anthropic >= 0.51, < 3` |
| LangChain / LangGraph | `langchain-core >= 0.2.3`；`langgraph >= 1.0.3` |
| AgentScope | `agentscope >= 1.0.8, < 2`；`>= 2.0.8, < 3` |
| LiteLLM | `litellm >= 1.53.1` |
| Google ADK | `google-adk >= 1.23` |
| Claude Agent SDK | `claude-agent-sdk >= 0.1.48` |

框架版本低于支持范围时，安装不会失败，但运行时该框架不会被采集。启动摘要会记录 `skipped: DependencyConflict` 及实际版本，其他已识别的插件继续工作。

## 安装探针

建议安装到应用使用的虚拟环境：

```bash
/path/to/venv/bin/pip install tencentcloud-agentobs-python-agent
```

安装前可先检查依赖变更：

```bash
/path/to/venv/bin/pip install --dry-run tencentcloud-agentobs-python-agent
```

离线环境可下载并执行安装包：

```bash
curl -O https://onesuite-pilot-1254139626.cos.ap-shanghai.myqcloud.com/agentobs-python-agent/latest/tencentcloud-agentobs-python-agent.tar.gz
tar -xzf tencentcloud-agentobs-python-agent.tar.gz
cd tencentcloud-agentobs-python-agent-*
./install.sh --python /path/to/venv/bin/python
```

安装脚本参数：

| 参数 | 作用 |
|---|---|
| `--python PATH` | 安装到指定 Python 环境 |
| `--check-only` | 只列出会被升级或降级的依赖，不安装 |
| `--yes` | 有依赖变更时不询问 |

注意事项：

- 已安装 `wrapt` 2.x 的环境会被降级为 1.x；探针暂不兼容 `wrapt` 2.x。
- PyPI 当前只有预发布版（0.1.0b5）。直接 `pip install tencentcloud-agentobs-python-agent` 即可装到该版本，无需加 `--pre`。
- 安装后，虚拟环境 `bin/` 目录会出现 `agentobs-instrument`。
- 升级时执行 `pip install -U tencentcloud-agentobs-python-agent`，升级后重启应用。
- 临时停用设置 `AGENTOBS_ENABLED=false`，无需卸载。

## 配置环境变量

在创建 Agent 可观测应用后，进入应用内「快速接入」，复制 Trace 日志主题 ID。

API Key 方式：

```bash
export CLS_REGION=ap-guangzhou
export CLS_API_KEY=<ApiKey>
export CLS_TRACE_TOPIC_ID=<TopicId>
export OTEL_SERVICE_NAME=my-agent-app
```

SecretId/SecretKey 方式：

```bash
export CLS_REGION=ap-guangzhou
export CLS_SECRET_ID=<SecretId>
export CLS_SECRET_KEY=<SecretKey>
export CLS_TRACE_TOPIC_ID=<TopicId>
export OTEL_SERVICE_NAME=my-agent-app
```

| 配置项 | 环境变量 | 必填 | 说明 |
|---|---|---|---|
| 地域 | `CLS_REGION` | 是 | 必须与 Trace 日志主题地域一致 |
| Trace 主题 | `CLS_TRACE_TOPIC_ID` | 是 | 填日志主题 ID，不填应用 ID |
| API Key | `CLS_API_KEY` | 与 SecretId/SecretKey 二选一 | 推荐；优先级高于长期密钥 |
| 长期密钥 | `CLS_SECRET_ID` / `CLS_SECRET_KEY` | 与 API Key 二选一 | 使用最小权限子账号凭证 |
| 应用名 | `OTEL_SERVICE_NAME` | 推荐 | 用于控制台筛选，不同应用使用不同名称 |
| 网络 | `CLS_NETWORK` | 否 | 默认 `internet`；云内网环境设为 `intranet` |

如需同时采集指标和运行记录，可额外配置 `CLS_METRIC_TOPIC_ID` 和 `CLS_LOG_TOPIC_ID`；不配置不影响调用链采集。

## 启动与验证

在原有启动命令前加 `agentobs-instrument`：

```bash
agentobs-instrument python app.py
```

然后执行一次包含模型调用的 Agent 任务，建议同时触发一个工具调用。等待约 10 秒后进入 Agent 可观测应用，按 `OTEL_SERVICE_NAME` 筛选，打开「调用链」，检查是否存在 `enter_application`、`invoke_agent`、`react round_N`、`chat`、`execute_tool` 等 Span。

典型调用树：

```text
enter_application              一轮对话入口：用户输入、最终回复、会话 ID
└─ invoke_agent                 Agent：模型调用次数、工具调用次数、Token 合计
   ├─ react round_1             第 1 轮推理
   │  ├─ chat                   模型调用：输入输出、Token、耗时、TTFT
   │  └─ execute_tool           工具调用：参数、结果、耗时、失败原因
   └─ react round_2
      └─ chat
```

## 会话关联与内容控制

未指定会话时，每轮对话自动生成会话 ID。可将同一会话的多轮请求归到一起：

```python
from tencentcloud.agentobs.api import set_session

with set_session("会话ID", user_id="用户ID", user_name="用户名"):
    result = agent.invoke(...)
```

探针默认采集提示词、模型输出、工具参数和结果。处理敏感数据时，可关闭消息内容采集：

```bash
export OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=NO_CONTENT
```

关闭后仍保留 Token、耗时、状态和各类 ID。

## 常见问题

| 现象 | 处理 |
|---|---|
| 启动打印 `AgentObs: not started, CLS configuration incomplete` | 检查 `CLS_REGION`、`CLS_TRACE_TOPIC_ID`，以及 `CLS_API_KEY` 或 `CLS_SECRET_ID`/`CLS_SECRET_KEY` 是否齐全 |
| `Failed to export span batch code: 401` | 检查 API Key 或长期密钥是否有效，是否对目标主题有写入权限 |
| `Failed to export code: 400` 等 4xx | 检查 Trace 主题 ID、地域；若配置了指标主题，检查其类型是否正确 |
| `Failed to export span batch code: 404` | 主题 ID 不存在或与 `CLS_REGION` 不匹配，或凭证无效；先核对主题 ID 与地域 |
| 控制台无 Trace 数据 | 检查是否填了应用 ID、主题是否已关联应用、地域是否一致、凭证是否有写权限、网络能否访问接入点、时间范围和应用名筛选是否正确 |
| 框架插件显示 `skipped` | 检查框架版本或依赖是否在支持范围内，具体原因看同一行启动摘要 |
| 只看到模型调用，没有 Agent 层 | 直接调用模型 SDK、未经过 Agent 框架时属预期行为 |

