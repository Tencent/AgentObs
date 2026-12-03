"""OpenAI Agents SDK 接入 AgentObs 的最小示例。"""
import os
from tencentcloud_agentobs_sdk_openai_agent import setup

setup()

from agents import Agent, Runner

agent = Agent(
    name="assistant",
    instructions="You are a helpful assistant.",
    model="gpt-4o",
)

result = Runner.run_sync(agent, "用一句话介绍你自己")
print(result.final_output)
