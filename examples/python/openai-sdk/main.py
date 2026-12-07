"""原生 OpenAI SDK 示例，配合 Python 探针使用。

直接使用 openai 客户端即可，业务代码不需要导入任何 Agent 可观测 SDK。
运行方式：agentobs-instrument python main.py
"""

import os

from openai import OpenAI


def main():
    client = OpenAI(
        api_key=os.environ.get("OPENAI_API_KEY", "<OpenAIApiKey>"),
        base_url=os.environ.get("OPENAI_BASE_URL"),
    )

    # 一次带函数调用的对话，便于验证 chat + tool Span
    messages = [{"role": "user", "content": "北京今天天气怎么样？"}]
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "查询指定城市的天气",
                "parameters": {
                    "type": "object",
                    "properties": {"city": {"type": "string"}},
                    "required": ["city"],
                },
            },
        }
    ]

    response = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=messages,
        tools=tools,
    )
    print(response.choices[0].message)


if __name__ == "__main__":
    main()
