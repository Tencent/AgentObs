# Langfuse SDK 直传示例

演示保留 Langfuse 埋点、改用 OTLP/HTTP Exporter 上报到 Agent 可观测。

## 运行

```bash
cd examples/python/langfuse
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export CLS_API_KEY='<ApiKey>'           # 推荐；也可改用下面的云 API 密钥
# export TENCENTCLOUD_SECRET_ID='<SecretId>'
# export TENCENTCLOUD_SECRET_KEY='<SecretKey>'
# export TENCENTCLOUD_TOKEN='<Token>'    # 仅 STS 临时密钥需要
export CLS_DEFAULT_REGION=ap-guangzhou
export CLS_TOPIC_ID='<TopicId>'
export SERVICE_NAME=langfuse-demo
export LANGFUSE_SESSION_ID='langfuse-demo-session'
export LANGFUSE_USER_ID='demo-user'

python main.py
```

`instrumentation.py` 必须在业务入口第一行引入，并把 Provider 与 Exporter 显式绑定到 Langfuse，避免其自带 Exporter 向 Langfuse Cloud 发送。

运行后等待约 10 秒，到控制台「调用链」查看 Trace；再到「会话」按 `langfuse-demo-session` 查看会话归组。
