# Langfuse SDK 接入（OTLP 直传）

> 说明如何保留已有 Langfuse 埋点，改用 OpenTelemetry OTLP/HTTP Exporter 把 Trace 写入日志主题。适用于已用 Langfuse 埋点的应用，以及暂未覆盖的框架或自研应用（兜底路径）。

## 核心结论

1. 方案是「Langfuse SDK + OTel OTLP/HTTP Exporter」，写入 `https://{region}.cls.tencentcs.com/v1/traces`，原有埋点代码不改。
2. 鉴权支持三种凭证，优先级 API Key > 云 API 长期密钥 > STS 临时密钥：API Key（推荐，`CLS_API_KEY`，请求头 `x-cls-apikey`）；SecretId/SecretKey（Basic `<SecretId>:<SecretKey>`）；STS 临时密钥（Basic `<TmpSecretId>#<Token>:<TmpSecretKey>`）。不支持匿名写入。
3. instrumentation 文件必须在业务入口**第一行**引入，否则全局 Provider 已被占用，收不到 Span。
4. 短生命周期脚本退出前必须调用 `shutdown()`，否则最后一批 Span 丢失。

## 1. 步骤总览

1. 配置 `.env`（凭证、地域、服务名）。
2. 安装依赖（Langfuse + OpenTelemetry）。
3. 创建 instrumentation 文件。
4. 在业务入口第一行引入 instrumentation。
5. 验证上报。

## 2. Python

### 2.1 安装依赖

```bash
pip install langfuse==3.15.0 opentelemetry-sdk==1.45.2 opentelemetry-exporter-otlp-proto-http==1.45.2
```

### 2.2 环境变量

```dotenv
CLS_API_KEY=<ApiKey>                 # 推荐
# 或云 API 长期密钥：
# TENCENTCLOUD_SECRET_ID=<SecretId>
# TENCENTCLOUD_SECRET_KEY=<SecretKey>
# 或 STS 临时密钥：再加 TENCENTCLOUD_TOKEN=<Token>（ID/Key 填 TmpSecretId/TmpSecretKey）
CLS_DEFAULT_REGION=ap-guangzhou
CLS_TOPIC_ID=<TopicId>
SERVICE_NAME=my-llm-app
```

### 2.3 instrumentation 文件

```python
# instrumentation.py
import os
import base64
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from langfuse import Langfuse

region = os.environ["CLS_DEFAULT_REGION"]
endpoint = f"https://{region}.cls.tencentcs.com/v1/traces"

headers = {"topic_id": os.environ["CLS_TOPIC_ID"]}
api_key = os.environ.get("CLS_API_KEY")
if api_key:
    headers["x-cls-apikey"] = api_key  # 推荐；优先级最高
else:
    secret_id = os.environ["TENCENTCLOUD_SECRET_ID"]
    secret_key = os.environ["TENCENTCLOUD_SECRET_KEY"]
    token = os.environ.get("TENCENTCLOUD_TOKEN")
    # 长期密钥 SecretId:SecretKey；STS 临时密钥 TmpSecretId#Token:TmpSecretKey
    auth_text = f"{secret_id}#{token}:{secret_key}" if token else f"{secret_id}:{secret_key}"
    headers["Authorization"] = "Basic " + base64.b64encode(auth_text.encode()).decode()

resource = Resource.create({"service.name": os.environ.get("SERVICE_NAME", "my-llm-app")})
provider = TracerProvider(resource=resource)
exporter = OTLPSpanExporter(
    endpoint=endpoint,
    headers=headers,
)
provider.add_span_processor(BatchSpanProcessor(exporter))

# 把 provider 与 exporter 显式绑定到 Langfuse，避免其自带 exporter 向 Langfuse Cloud 发送
langfuse = Langfuse(tracer_provider=provider)
```

在业务入口**第一行**：

```python
import instrumentation  # noqa: F401
```

退出前调用：

```python
langfuse.shutdown()
```

## 3. TypeScript / Node.js

安装依赖（`@langfuse/*@6.1.1`、`@opentelemetry/sdk-node@0.223.2` 等），同样用 OTLP/HTTP Exporter 指向 `https://{region}.cls.tencentcs.com/v1/traces`，退出前 `await sdk.shutdown()`。请求头按凭证选择：

```ts
const headers = process.env.CLS_API_KEY
  ? { "x-cls-apikey": process.env.CLS_API_KEY, topic_id: topicId }
  : { Authorization: `Basic ${auth}`, topic_id: topicId };  // auth 同 Python 的 Basic 串
```

## 4. 字段映射

顶层字段来自 OTel Span；Langfuse 业务属性在 `attribute` 内，常见：

| 语义 | 常见属性 |
|---|---|
| 用户 | `langfuse.user.id`、`user.id`、`userId` |
| 会话 | `langfuse.session.id`、`session.id`、`sessionId` |
| 模型 | `langfuse.observation.model.name`、`gen_ai.request.model` |
| 输入/输出 | `langfuse.observation.input` / `output` |
| Token | `gen_ai.usage.input_tokens` / `output_tokens` |
| 类型/级别 | `langfuse.observation.type`、`langfuse.observation.level` |

分析前先抽样确认实际属性名，不要把这些属性当成顶层字段。

## 5. 验证

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

## 6. 常见问题

完整可运行示例见 [`examples/python/langfuse`](../../examples/python/langfuse)。

| # | 现象 | 原因 | 处理 |
|---|---|---|---|
| 1 | 启动打印 `Failed to export span batch code: 401` | Langfuse 自带 exporter 用占位密钥向 Langfuse Cloud 发送 | 用 `Langfuse(tracer_provider=..., span_exporter=...)` 显式绑定 |
| 2 | 没有任何 Span | instrumentation 晚于 `langfuse` 导入 | 放在入口第一行 |
| 3 | 脚本结束最后一批丢失 | 未刷新 | `langfuse.shutdown()` / `await sdk.shutdown()` |
| 4 | TypeScript 只导出部分 Span | `LangfuseSpanProcessor` 默认过滤 | 传 `shouldExportSpan: () => true` |
| 5 | TypeScript 数据长时间不出现 | `flushInterval` 单位是秒 | 写 `5`，不要写 `5000` |
| 6 | STS 上报一段时间后失败 | 临时密钥过期 | 定期刷新并重启应用 |
| 7 | 用户/会话维度为空 | 未传递属性 | 用 `propagate_attributes` 传递 |

## 7. 权限与采样

写入目标主题需要 `cls:pushLog`。生产建议配置采样（如 `ParentBased(TraceIdRatioBased(0.1))`）控制写入量。
