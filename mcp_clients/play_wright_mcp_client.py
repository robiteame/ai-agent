from langchain_classic.agents import create_tool_calling_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

from app.common import qwen_llm, chatPrompt_template

client = MultiServerMCPClient(
    {
        "mcpServers": {
            "playwright": {
                "args": [
                    "@playwright/mcp@latest"
                ],
                "command": "npx"
            }
        }
    }
)
tools = client.get_tools()
agent = create_tool_calling_agent(
    llm=qwen_llm,
    tools = tools,
    prompt=chatPrompt_template
)