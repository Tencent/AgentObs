"""LangGraph ReAct Agent 接入 AgentObs 的示例。

运行前先通过环境变量配置 CLS_ENDPOINT / CLS_TOPIC_ID，以及 CLS_API_KEY（推荐）或 CLS_SECRET_ID + CLS_SECRET_KEY。
"""
import os
from tencentcloud_agentobs_sdk_langchain import CLSConfig, setup


def _is_set(value) -> bool:
    return bool(value) and not value.startswith("<")


def setup_observability() -> None:
    required = {
        "CLS_ENDPOINT": os.environ.get("CLS_ENDPOINT"),
        "CLS_TOPIC_ID": os.environ.get("CLS_TOPIC_ID"),
        "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY"),
    }
    missing = [name for name, value in required.items() if not _is_set(value)]
    has_api_key = _is_set(os.environ.get("CLS_API_KEY"))
    has_secret = _is_set(os.environ.get("CLS_SECRET_ID")) and _is_set(os.environ.get("CLS_SECRET_KEY"))
    if not has_api_key and not has_secret:
        missing.append("CLS_API_KEY（或 CLS_SECRET_ID + CLS_SECRET_KEY）")
    if missing:
        raise SystemExit("缺少环境变量: " + ", ".join(missing) + "，请先配置后再运行。")

    setup(
        CLSConfig(
            endpoint=os.environ["CLS_ENDPOINT"],
            topic_id=os.environ["CLS_TOPIC_ID"],
            api_key=os.environ.get("CLS_API_KEY") if has_api_key else None,
            secret_id=None if has_api_key else os.environ["CLS_SECRET_ID"],
            secret_key=None if has_api_key else os.environ["CLS_SECRET_KEY"],
            service_name=os.environ.get("CLS_SERVICE_NAME", "langchain-reagent"),
            content_mode=os.environ.get("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "truncate"),
        )
    )


def run_demo() -> str:
    from langchain_core.tools import tool
    from langchain_openai import ChatOpenAI
    from langgraph.prebuilt import create_react_agent

    @tool
    def get_weather(city: str) -> str:
        """查询示例城市的天气。"""
        return {"北京": "晴 26℃"}.get(city, "晴 25℃")

    agent = create_react_agent(
        ChatOpenAI(model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"), temperature=0),
        tools=[get_weather],
    )
    result = agent.invoke(
        {"messages": [("user", "北京天气怎么样？请基于查询结果回答。")]},
        config={"run_name": "weather-agent-demo", "tags": ["demo", "langgraph"]},
    )
    return result["messages"][-1].content


if __name__ == "__main__":
    setup_observability()
    print(run_demo())
