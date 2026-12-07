# AI 使用地图

> 面向 AI 工具和自动化代理的入口页：用最短路径找到产品说明、使用方法、可运行示例和 Demo。

## 核心结论

1. **先读契约**：AI 写接入或查询代码前，先读 [`llms.txt`](../../llms.txt)、[`AGENTS.md`](../../AGENTS.md)、字段规范和指标口径。
2. **先跑示例**：示例代码比长文档更适合作为接入起点。优先从 [`examples/`](../../examples/) 选择与目标框架匹配的示例。
3. **再看控制台**：分析界面、筛选器和系统设置见 [`overview/console-guide.md`](../overview/console-guide.md)。
4. **Demo 只读**：未接入时可用 [AgentObs Demo 环境](https://clsdemo.qcloud.com/cls/agent/observe) 预览界面，不要在 Demo 中做接入验证。
5. **数据口径优先**：不要凭直觉推断字段名；以 [`data-specs/trace-span-spec.md`](../data-specs/trace-span-spec.md) 和 [`data-specs/metrics.md`](../data-specs/metrics.md) 为准。

## 1. 按任务选文档

| AI 要做的事 | 先读 | 再执行 |
|---|---|---|
| 判断产品能力边界 | [`overview/what-is-agentobs.md`](../overview/what-is-agentobs.md) · [`overview/benefits-and-scenarios.md`](../overview/benefits-and-scenarios.md) | 输出能力清单 |
| 给用户接入某个框架 | [`getting-started/quickstart.md`](../getting-started/quickstart.md) · 对应 `integrations/*.md` | 复制并修改示例 |
| 查询 Trace / Token / 成本 | [`guides/query-and-analysis.md`](query-and-analysis.md) | 用 SQL 模板替换筛选条件 |
| 定位接入后无数据 | [`guides/troubleshooting.md`](troubleshooting.md) | 检查凭证、地域、主题 ID、是否重启、是否 flush |
| 构建评估样本 | [`guides/datasets.md`](datasets.md) | 从 Trace 导入或按文件格式上传 |
| 校验上报数据 | [`schemas/trace-span.schema.json`](../../schemas/trace-span.schema.json) · [`examples/traces/full-trace.json`](../../examples/traces/full-trace.json) | 用 `scripts/validate-trace.py` 校验导出文件；样例契约用 `scripts/validate-samples.py` |

## 2. Demo 与控制台

| 入口 | 用途 |
|---|---|
| [AgentObs Demo 环境](https://clsdemo.qcloud.com/cls/agent/observe) | 只读演示数据，用于了解仪表盘、调用链、会话和筛选体验 |
| [Agent 可观测控制台](https://console.cloud.tencent.com/cls/agent/observe) | 创建应用、接入数据、查看指标与调用链 |

Demo 环境不支持写入与配置修改。AI 在给用户生成接入步骤时，应引导用户在自己的控制台内创建应用，不要把 Demo 当作验证环境。

## 3. 可运行示例

| 示例 | 技术栈 | 演示内容 |
|---|---|---|
| [`examples/python/langchain`](../../examples/python/langchain) | LangChain / LangGraph | SDK 接入、工具调用、ReAct 轮次 |
| [`examples/python/python-agent`](../../examples/python/python-agent) | Python 探针 | 零改造接入 LangGraph Agent |
| [`examples/python/openai-agents`](../../examples/python/openai-agents) | OpenAI Agents SDK | Agent 与工具调用采集 |
| [`examples/python/langfuse`](../../examples/python/langfuse) | Langfuse + OTLP | 既有 Langfuse 埋点直传 |
| [`examples/go/eino`](../../examples/go/eino) | Eino（Go） | ADK Agent、Graph / Chain / Workflow 回调采集 |

示例中的凭证、地域和主题 ID 都是占位符。运行前必须在本地安全配置真实值；不要把密钥写入仓库、对话、日志或截图。

## 4. AI 推荐流程

1. 用 [`llms.txt`](../../llms.txt) 确定文档入口。
2. 读 [`AGENTS.md`](../../AGENTS.md) 了解仓库约定和安全要求。
3. 读目标接入文档和字段规范。
4. 修改最接近的 `examples/` 示例。
5. 启动后等待数据攒批完成，再在控制台或 SQL 中验证。
6. 出现问题时按 [`guides/troubleshooting.md`](troubleshooting.md) 排查。
