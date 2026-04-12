import asyncio
import os

from dotenv import load_dotenv
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.utils.function_calling import convert_to_openai_tool
from langchain_experimental.tools import PythonREPLTool
from langchain_mcp_adapters.client import MultiServerMCPClient
from app.common import qwen_llm, llm, get_weather, get_weather_forecast, file_toolkit

load_dotenv(override=True)


async def run_agent(query):
    gaode_map_key = os.getenv("AMAP_MCP_API")
    client = MultiServerMCPClient(
        {
            "search": {
                "url": f"https://mcp.amap.com/sse?key={gaode_map_key}",
                "transport": "sse",
            }
        }
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是一个有帮助的智能助手。请仔细分析用户问题并使用提供的工具或者MCP来回答问题。",
            ),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    # 获取工具并修剪描述长度
    tools = await client.get_tools()
    repl_tool = PythonREPLTool()
    tools.append(repl_tool)
    tools.append(get_weather_forecast)
    tools.append(get_weather)
    file_tools = [convert_to_openai_tool(t) for t in file_toolkit.get_tools()]
    tools.extend(file_tools)

    # for tool in tools:
    #     print(f"工具名称：{tool.name}\n工具描述：{tool.description}\n 工具参数：{tool.args_schema}\n")

    # 创建 Tool Calling Agent（兼容 Qwen 模型）
    agent = create_tool_calling_agent(llm=qwen_llm, tools=tools, prompt=prompt)
    # 创建代理执行器
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=10,  # 增加最大迭代次数
        return_intermediate_steps=True,  # 返回中间步骤以便调试
        handle_parsing_errors=True,
    )

    # 运行代理
    print(f"\n开始处理问题：{query}\n")
    agent_response = await agent_executor.ainvoke({"input": query})

    # 打印中间步骤
    intermediate_steps = agent_response.get("intermediate_steps", [])
    if intermediate_steps:
        print(f"\n执行了 {len(intermediate_steps)} 个步骤:")
        for i, (action, observation) in enumerate(intermediate_steps, 1):
            print(f"\n步骤 {i}:")
            print(f"  动作：{action.tool}")
            print(f"  输入：{action.tool_input}")
            print(f"  结果：{observation}")

    # 返回格式化的响应
    return {
        "status": "success",
        "result": agent_response.get("output", ""),
        "steps": len(intermediate_steps),
    }


if __name__ == "__main__":
    # 使用 asyncio.run() 运行异步函数
    result = asyncio.run(
        run_agent(
            query="""
    目标:
    - 明天上午10点我要从成都九兴大道到成都太古里
    - 线路选择: 公共交通或者打车
    - 考虑出现实际和路线,以及天气状况
    
    要求:
    - 制作网页来展示出行线路和位置,输出一个HTML页面到:C://Users/zhang/Desktop/DesktopDocument/ai-agent/.temp
    - 网页使用简约美观的页面风格,以及卡片展示
    - 行程规划的结果能够在高德APP中展示,并集成到H5页面
    """
        )
    )
    print(result)
