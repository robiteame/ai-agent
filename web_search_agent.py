"""
增强版测试用Agent - 具备联网搜索能力并将结果加入上下文
基于项目中的common.py构建
"""
import os
import asyncio
from typing import Dict, Any, List
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper  # 替代SerpAPI，无需API密钥
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.memory import ConversationBufferMemory
from dotenv import load_dotenv

from app.common import qwen_llm, llm

# 加载环境变量
load_dotenv()

@tool
def internet_search(query: str) -> str:
    """
    搜索互联网以获取最新的信息和数据
    使用DuckDuckGo避免需要API密钥
    """
    search = DuckDuckGoSearchAPIWrapper()
    results = search.run(query)
    return results

# 设置记忆组件以保持对话上下文
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

class SearchEnabledAgent:
    """
    具备联网搜索能力的测试Agent
    可以进行网络搜索并将结果加入对话上下文
    """

    def __init__(self, use_qwen=False):
        self.llm = qwen_llm if use_qwen else llm
        self.tools = [internet_search]
        self.memory = memory

        # 创建代理提示
        prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个具备联网搜索能力的智能助手。你可以通过搜索互联网获取最新信息并将其整合到对话中。请合理使用搜索工具，当遇到需要实时信息的问题时主动搜索。"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

        # 创建工具调用代理
        agent = create_tool_calling_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )

        # 创建代理执行器
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            memory=self.memory,
            handle_parsing_errors=True
        )

    def search_and_add_context(self, query: str) -> Dict[str, Any]:
        """
        执行搜索并将结果添加到上下文中
        """
        search_results = internet_search.run(query)

        # 将搜索结果手动添加到记忆中
        self.memory.save_context(
            {"input": f"Search query: {query}"},
            {"output": f"Search results: {search_results}"}
        )

        return {
            "query": query,
            "search_results": search_results,
            "status": "completed"
        }

    def chat(self, message: str) -> str:
        """
        与Agent进行对话
        """
        response = self.agent_executor.invoke({"input": message})
        return response

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """
        获取对话历史
        """
        return self.memory.load_memory_variables({})["chat_history"]

    def clear_context(self):
        """
        清除对话历史
        """
        self.memory.clear()


# 独立的测试函数
async def test_search_agent():
    """
    测试搜索Agent的功能
    """
    print("初始化搜索Agent...")
    agent = SearchEnabledAgent(use_qwen=True)  # 使用Qwen模型

    print("\n=== 测试直接搜索功能 ===")
    query = "今天成都的天气"
    result = agent.search_and_add_context(query)
    print(f"搜索查询: {result['query']}")
    print(f"搜索结果长度: {len(result['search_results'])} 字符")
    print(f"搜索结果预览: {result['search_results'][:200]}...")  # 只显示前200个字符

    print("\n=== 测试对话功能（询问基于搜索结果的问题）===")
    response = agent.chat("根据刚才的搜索结果，告诉我成都今天的天气怎么样？")
    print(f"Agent回复: {response['output']}")

    print("\n=== 测试需要联网搜索的问题 ===")
    response2 = agent.chat("请搜索一下最近的科技新闻")
    print(f"Agent回复: {response2['output']}")

    print("\n=== 对话历史 ===")
    history = agent.get_conversation_history()
    for i, item in enumerate(history):
        print(f"[{i+1}] {item}")

    print("\n=== 再次测试搜索上下文保持 ===")
    response3 = agent.chat("成都今天适合户外活动吗？基于天气情况给出建议。")
    print(f"Agent回复: {response3['output']}")


# 更简化的测试版本，如果上面的出现问题
def simple_search_test():
    """
    简化版搜索测试，仅验证工具是否能正常工作
    """
    print("=== 简化版搜索测试 ===")
    search = DuckDuckGoSearchAPIWrapper()

    # 测试简单搜索
    query = "Python编程语言最新动态"
    print(f"正在搜索: {query}")
    results = search.run(query)

    print(f"搜索结果长度: {len(results)} 字符")
    print(f"搜索结果预览: {results[:300]}...")

    # 验证结果是否包含有用信息
    if len(results) > 0 and "error" not in results.lower():
        print("✓ 搜索工具正常工作")
        return True
    else:
        print("✗ 搜索工具可能存在问题")
        return False


if __name__ == "__main__":
    print("开始测试联网搜索Agent...")

    # 首先运行简化测试
    success = simple_search_test()

    if success:
        print("\n" + "="*50)
        print("运行完整版测试...")
        try:
            asyncio.run(test_search_agent())
        except Exception as e:
            print(f"完整测试出现错误: {e}")
            print("这可能是由于网络连接或API访问问题导致的")
    else:
        print("简化测试失败，检查依赖是否安装正确")