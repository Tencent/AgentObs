"""Python 探针示例：业务代码零改动。

运行：agentobs-instrument python app.py
探针自动采集 OpenAI SDK 的模型调用。
"""
from openai import OpenAI

client = OpenAI()

resp = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "用一句话介绍你自己"}],
)
print(resp.choices[0].message.content)
