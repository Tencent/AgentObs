# Langfuse SDK 直传示例

演示保留 Langfuse 埋点、改用 OTLP/HTTP Exporter 上报到 Agent 可观测。

## 运行

```bash
cd examples/python/langfuse
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export TENCENTCLOUD_SECRET_ID='<SecretId>'
export TENCENTCLOUD_SECRET_KEY='<SecretKey>'
export CLS_DEFAULT_REGION=ap-guangzhou
export CLS_TOPIC_ID='<TopicId>'
export SERVICE_NAME=langfuse-demo

python main.py
```

`instrumentation.py` 必须在业务入口第一行引入，并把 Provider 与 Exporter 显式绑定到 Langfuse，避免其自带 Exporter 向 Langfuse Cloud 发送。
