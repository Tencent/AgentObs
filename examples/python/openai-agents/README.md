# OpenAI Agents SDK 接入示例

演示用 `tencentcloud-agentobs-sdk-openai-agent` 接入 OpenAI Agents SDK。

## 运行

```bash
cd examples/python/openai-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_SECRET_ID='<SecretId>'
export CLS_SECRET_KEY='<SecretKey>'
export OPENAI_API_KEY='<OpenAiApiKey>'

python main.py
```
