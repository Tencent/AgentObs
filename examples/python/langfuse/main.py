"""Langfuse 直传示例：入口第一行引入 instrumentation。"""
import instrumentation  # noqa: F401
from langfuse import Langfuse

langfuse = Langfuse()

trace = langfuse.trace(name="langfuse-demo")
generation = trace.generation(
    name="answer",
    model="gpt-4o",
    input={"question": "用一句话介绍你自己"},
)
generation.end(output="我是你的智能助手。")

langfuse.shutdown()
