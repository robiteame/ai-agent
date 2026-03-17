import asyncio
import sys
import os

from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_mcp_adapters.client import MultiServerMCPClient
from app.common import qwen_llm, llm
from langchain_core.prompts import ChatPromptTemplate


async def create_mcp_stdio_client():
    # 获取当前 Python 解释器路径
    python_executable = sys.executable
    # 获取服务器脚本的绝对路径
    server_script_path = os.path.abspath(
        "C:/Users/zhang/Desktop/DesktopDocument/ai-agent/mcp_clients/stdio/mcp_stdio_server.py"
    )
    # 使用 MultiServerMCPClient 配置 MCP服务器
    client = MultiServerMCPClient({
        "math_tools": {
            "transport": "stdio",
            "command": python_executable,
            "args": [server_script_path],
        }
    })

    try:
        # 获取工具
        tools = await client.get_tools()
        print(f"工具：{[tool.name for tool in tools]}")

        # 创建适合 Tool Calling Agent 的 Prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个{role}专家，擅长{domain}领域的计算。"),
            ("human", "{input_variable}"),
            ("placeholder", "{agent_scratchpad}"),
        ])

        # 创建新的 Agent
        print("正在创建 Agent...")
        agent = create_tool_calling_agent(
            llm=llm,
            tools=tools,
            prompt=prompt
        )

        # 创建执行器
        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True
        )

        result = await agent_executor.ainvoke({
            "role": "计算",
            "domain": "数学运算",
            "input_variable": "391*212=?"
        })
        print(f"执行结果：{result}")

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise
    finally:
        print("完成执行，无需手动清理资源")


if __name__ == "__main__":
    asyncio.run(create_mcp_stdio_client())
