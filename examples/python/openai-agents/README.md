# OpenAI Agents SDK ReAct 接入示例

演示用 `tencentcloud-agentobs-sdk-openai-agent` 接入 OpenAI Agents SDK。示例包含工具调用，可在控制台验证 `agent → step → chat / tool` 链路。

## 运行

```bash
cd examples/python/openai-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_API_KEY='<ApiKey>'           # 推荐；也可改用下面两行
# export CLS_SECRET_ID='<SecretId>'
# export CLS_SECRET_KEY='<SecretKey>'
export OPENAI_API_KEY='<OpenAiApiKey>'
export OPENAI_MODEL='gpt-4o-mini'

python main.py
```

运行后等待约 10 秒，到控制台「调用链」查看最新 Trace，确认存在 Agent、Step、Chat 与 Tool Span。
