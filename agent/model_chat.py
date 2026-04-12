import logging
import os
from dotenv import load_dotenv

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.redis import RedisSaver
from langchain.agents import create_agent

from agent.model.model import llm
from agent.tools.file_tools import file_tools

# 加载环境变量
load_dotenv(override=True)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_agent():
    redis_url = os.getenv("REDIS_URL", "redis://:2457762519Zs!@101.43.110.4:6379")
    config = RunnableConfig(configurable={"thread_id": 1})

    with RedisSaver.from_conn_string(redis_url) as checkpointer:
        checkpointer.setup()

        logger.info("开始创建 Agent...")
        agent = create_agent(
            model=llm,
            tools=file_tools,
            checkpointer=checkpointer,
        )

    logger.info("开始第一次对话...")
    res = agent.invoke(input={"messages": [("user", "你好，我是 Sam")]}, config=config)
    print(res)

    logger.info("开始第二次对话...")
    res = agent.invoke(input={"messages": [("user", "我是谁？")]}, config=config)
    print(res)


if __name__ == '__main__':
    run_agent()
