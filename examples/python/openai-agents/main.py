import os
from tencentcloud_agentobs_sdk_openai_agent import CLSConfig, setup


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
        )
    )


def run_demo() -> str:
    from agents import Agent, Runner, function_tool

    @function_tool
    def get_weather(city: str) -> str:
        """查询示例城市的天气。"""
        return {"北京": "晴 26℃"}.get(city, "晴 25℃")

    agent = Agent(
        name="weather-agent-demo",
        instructions="需要天气数据时先调用工具，再用中文回答。",
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        tools=[get_weather],
    )
    result = Runner.run_sync(agent, "北京天气怎么样？请基于查询结果回答。")
    return result.final_output


if __name__ == "__main__":
    setup_observability()
    print(run_demo())
