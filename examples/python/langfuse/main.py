"""Langfuse 直传示例：入口第一行引入 instrumentation。"""
import os

import instrumentation  # noqa: F401  # 同时校验环境变量
from langfuse import Langfuse

langfuse = Langfuse()

trace = langfuse.trace(
    name="langfuse-demo",
    session_id=os.environ.get("LANGFUSE_SESSION_ID", "langfuse-demo-session"),
    user_id=os.environ.get("LANGFUSE_USER_ID", "demo-user"),
)
generation = trace.generation(
    name="answer",
    model="gpt-4o",
    input={"question": "用一句话介绍你自己"},
)
generation.end(output="我是你的智能助手。")

langfuse.shutdown()
