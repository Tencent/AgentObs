"""AgentScope Python 接入骨架。

在创建 Agent、模型、工具前调用 init() 即可自动插桩。
下方 Agent / model / toolkit / UserMsg 的导入与构造依赖实际 AgentScope 版本，按业务环境补全。
"""

import asyncio

from tencentcloud_agentobs_sdk_agentscope import init


def main():
    init()

    # 按实际 AgentScope 版本补全导入与构造，例如：
    # from agentscope.agent import AgentBase
    # from agentscope.message import Msg
    #
    # agent = Agent(...)
    # reply = asyncio.run(agent.reply(UserMsg(name="user", content="北京天气怎么样？")))


if __name__ == "__main__":
    main()
