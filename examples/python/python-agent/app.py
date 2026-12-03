"""Python 探针 + LangGraph ReAct Agent 示例。

运行：agentobs-instrument python app.py
探针自动采集模型调用、工具调用和 Agent 推理轮次。
"""
import os

def run_demo() -> str:
    from langchain_core.tools import tool
    from langchain_openai import ChatOpenAI
    from langgraph.prebuilt import create_react_agent

    @tool
    def get_weather(city: str) -> str:
        """查询示例城市的天气。"""
        return {"北京": "晴 26℃"}.get(city, "晴 25℃")

    llm = ChatOpenAI(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
    )
    agent = create_react_agent(llm, tools=[get_weather])
    result = agent.invoke(
        {"messages": [("user", "北京天气怎么样？请基于查询结果回答。")]},
        config={"run_name": "python-probe-reagent", "tags": ["demo", "python-probe"]},
    )
    return result["messages"][-1].content


if __name__ == "__main__":
    print(run_demo())
