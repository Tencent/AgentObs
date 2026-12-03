# LangChain / LangGraph 接入示例

演示如何用 `tencentcloud-agentobs-sdk-langchain` 把 LangChain 应用接入 AgentObs。

## 运行前提

- Python 3.9+
- 已在 CLS 控制台创建 Agent 应用，取得 Trace 日志主题 ID
- 具备目标主题 `cls:pushLog` 权限的 CAM 子账号密钥

## 运行

```bash
cd examples/python/langchain
pip install -r requirements.txt

export CLS_SECRET_ID='<SecretId>'
export CLS_SECRET_KEY='<SecretKey>'
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'

python main.py
```

运行后到控制台「调用链」查看最新 Trace。
