"""Langfuse 直传示例：入口第一行引入 instrumentation。"""
import os

import instrumentation  # noqa: F401
from langfuse import Langfuse

required = {
    "TENCENTCLOUD_SECRET_ID": os.environ.get("TENCENTCLOUD_SECRET_ID"),
    "TENCENTCLOUD_SECRET_KEY": os.environ.get("TENCENTCLOUD_SECRET_KEY"),
    "CLS_DEFAULT_REGION": os.environ.get("CLS_DEFAULT_REGION"),
    "CLS_TOPIC_ID": os.environ.get("CLS_TOPIC_ID"),
}
missing = [name for name, value in required.items() if not value or value.startswith("<")]
if missing:
    raise SystemExit("缺少环境变量: " + ", ".join(missing) + "，请先配置后再运行。")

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
