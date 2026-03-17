from langchain_classic.agents import AgentExecutor
from langchain_classic.agents import create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from numpy.f2py.crackfortran import verbose

from app.common import create_calc_tools, llm, qwen_llm, prompt, json_format_instructions

tools = create_calc_tools()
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

print(agent_executor.invoke({
    "input": "100*20=?",
    "format_instructions": json_format_instructions
})['output'])



