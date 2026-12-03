import os
from tencentcloud_agentobs_sdk_openai_agent import CLSConfig, setup


def setup_observability() -> None:
    required = {
        "CLS_SECRET_ID": os.environ.get("CLS_SECRET_ID"),
        "CLS_SECRET_KEY": os.environ.get("CLS_SECRET_KEY"),
        "CLS_ENDPOINT": os.environ.get("CLS_ENDPOINT"),
        "CLS_TOPIC_ID": os.environ.get("CLS_TOPIC_ID"),
        "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY"),
    }
    missing = [name for name, value in required.items() if not value or value.startswith("<")]
    if missing:
        raise SystemExit("缺少环境变量: " + ", ".join(missing) + "，请先配置后再运行。")

    setup(
        CLSConfig(
            endpoint=os.environ["CLS_ENDPOINT"],
            topic_id=os.environ["CLS_TOPIC_ID"],
            secret_id=os.environ["CLS_SECRET_ID"],
            secret_key=os.environ["CLS_SECRET_KEY"],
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
