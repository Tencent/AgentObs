# OpenAI Agents SDK 接入

> 安装 `tencentcloud-agentobs-sdk-openai-agent` 后，在首次 `Runner.run()` / `Runner.run_sync()` 前调用 `setup()`，即可自动采集 Agent、推理轮次、模型调用、工具调用和子 Agent。

## 核心结论

1. 一个 `setup()` 完成插桩，原有 Agent 代码不改。
2. `setup()` 必须在首次运行 Agent 前调用，且建议只调用一次，避免重复 Trace。
3. 支持显式传 `CLSConfig`，或全部从环境变量读取后 `setup()`。
4. 观测链路不阻断业务：配置缺失时降级输出诊断，网络异常时缓冲重试。

## 安装与配置

```bash
pip install tencentcloud-agentobs-sdk-openai-agent
```

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>          # 推荐；也可改用 CLS_SECRET_ID / CLS_SECRET_KEY
export OPENAI_API_KEY=<OpenAiApiKey>
```

| 环境变量 | 必填 | 说明 |
|---|---|---|
| `CLS_ENDPOINT` | 是 | 地域接入点域名，与 Trace 主题同地域，不含协议前缀和路径 |
| `CLS_TOPIC_ID` | 是 | Trace 日志主题 ID，不填应用 ID |
| `CLS_API_KEY` | 二选一 | 推荐凭证，设置后忽略 `CLS_SECRET_ID` / `CLS_SECRET_KEY` |
| `CLS_SECRET_ID` / `CLS_SECRET_KEY` | 二选一 | 没有 API Key 时使用 |
| `OPENAI_API_KEY` | 是 | OpenAI 模型服务 API Key |

## 初始化采集

```python
import os
from tencentcloud_agentobs_sdk_openai_agent import CLSConfig, setup

setup(
    CLSConfig(
        endpoint=os.environ["CLS_ENDPOINT"],
        topic_id=os.environ["CLS_TOPIC_ID"],
        api_key=os.environ.get("CLS_API_KEY"),      # 为空时回落到 SecretId/SecretKey
        secret_id=os.environ.get("CLS_SECRET_ID"),
        secret_key=os.environ.get("CLS_SECRET_KEY"),
    )
)
```

```python
from tencentcloud_agentobs_sdk_openai_agent import setup
from agents import Agent, Runner

setup()

agent = Agent(
    name="assistant",
    instructions="You are a helpful assistant.",
    model="gpt-4o",
)

result = Runner.run_sync(agent, "北京天气怎么样？")
print(result.final_output)
```

## 验证

1. 运行一次包含模型调用的任务，建议同时触发工具调用。
2. 进入应用「调用链」，选择对应时间范围。
3. 打开最新 Trace，检查 Agent、Step、Chat、Tool 或 Embedding 等 Span。
4. 点开 Span 查看耗时、状态、输入输出、Token 用量和请求参数。

## 常见问题

完整可运行示例见 [`examples/python/openai-agents`](../../examples/python/openai-agents)。

| 现象 | 处理 |
|---|---|
| 控制台无 Trace | 确认 `setup()` 在首次运行前执行；地域、主题 ID、凭证和网络正确；等待一个刷新周期 |
| 缺消息或工具内容 | 检查内容采集是否 `off`；关闭后调用树、Token、耗时和状态仍上报 |
| 重复 Trace | 检查是否重复调用 `setup()`，或多组件写同一主题 |
| 子 Agent 不在调用树 | 确认子 Agent 通过标准方式执行，且在 `Runner` 的 Trace 生命周期内 |
| 上报异常是否影响业务 | 不阻断；配置缺失降级输出诊断，网络异常缓冲重试 |
