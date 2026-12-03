"""LangChain 接入 AgentObs 的最小示例。

运行前先通过环境变量配置 CLS_SECRET_ID / CLS_SECRET_KEY / CLS_ENDPOINT / CLS_TOPIC_ID。
"""
import os

CLS_SECRET_ID = os.environ.get("CLS_SECRET_ID", "")
CLS_SECRET_KEY = os.environ.get("CLS_SECRET_KEY", "")
CLS_ENDPOINT = os.environ.get("CLS_ENDPOINT", "ap-guangzhou.cls.tencentcs.com")
CLS_TOPIC_ID = os.environ.get("CLS_TOPIC_ID", "")

required = {"CLS_SECRET_ID": CLS_SECRET_ID, "CLS_SECRET_KEY": CLS_SECRET_KEY, "CLS_TOPIC_ID": CLS_TOPIC_ID}
missing = [k for k, v in required.items() if not v or v.startswith("<")]
if missing:
    raise SystemExit("缺少环境变量: " + ", ".join(missing) + "，请先配置后再运行。")


def setup_observability() -> None:
    try:
        from tencentcloud_agentobs_sdk_langchain import setup  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("未安装 tencentcloud-agentobs-sdk-langchain，请先执行 pip install -r requirements.txt") from exc

    os.environ["CLS_SECRET_ID"] = CLS_SECRET_ID
    os.environ["CLS_SECRET_KEY"] = CLS_SECRET_KEY
    os.environ["CLS_ENDPOINT"] = CLS_ENDPOINT
    os.environ["CLS_TOPIC_ID"] = CLS_TOPIC_ID
    setup()


def run_demo() -> str:
    try:
        from langchain_openai import ChatOpenAI  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("未安装 langchain-openai，请先执行 pip install -r requirements.txt") from exc

    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    return llm.invoke("用一句话介绍腾讯云日志服务").content


if __name__ == "__main__":
    setup_observability()
    print(run_demo())
