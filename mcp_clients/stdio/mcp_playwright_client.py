import asyncio
import os
import sys

# 将项目根目录添加到 Python 路径中
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.prompts import ChatPromptTemplate
from app.common import qwen_llm, llm

config_path = os.path.join(os.path.dirname(__file__), "playwright_config.js")

async def create_playwright_mcp():
    client = MultiServerMCPClient({
        "playwright": {
            "transport": "stdio",
            "command": "npx",
            "args": [
                "@playwright/mcp@latest",
                "--browser", "chromium",  # 使用内置的 chromium
                "--headless"  # 无头模式
            ]
        }
    })

    try:
        # 获取工具
        print("正在加载 Playwright MCP 工具...")
        tools = await client.get_tools()
        print(f"成功加载工具：{[tool.name for tool in tools]}")

        # 创建适合 Tool Calling Agent 的 Prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个{role}专家，擅长{domain}领域。"),
            ("human", "{input_variable}"),
            ("placeholder", "{agent_scratchpad}"),
        ])

        # 创建新的 Agent
        print("正在创建 Agent...")
        agent = create_tool_calling_agent(
            llm=qwen_llm,
            tools=tools,
            prompt=prompt
        )

        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True
        )

        result = await agent_executor.ainvoke({
            "role": "信息检索",
            "domain": "运用 MCP 进行浏览器自动化",
            "input_variable": "描述一下langgraph框架并截图"
        })

        print(f"\n执行结果：{result}")

    except Exception as e:
        import traceback
        print(f"发生错误: {e}")
        traceback.print_exc()
        raise
    finally:
        print("完成执行，无需手动清理资源")


if __name__ == '__main__':
    asyncio.run(create_playwright_mcp())
