import uuid

from langchain_community.chat_message_histories import (
    ChatMessageHistory,
    FileChatMessageHistory,
)
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableWithMessageHistory
from langchain_community.agent_toolkits.file_management import FileManagementToolkit
from langchain_core.utils.function_calling import convert_to_openai_tool

from agent.model.model import llm, deepseek_llm
from agent.prompts.multi_chat_prompts import prompt

file_toolkit = FileManagementToolkit(
    root_dir="C:/Users/zhang/Desktop/DesktopDocument/ai-agent/agent/.temp"
)
file_tools = file_toolkit.get_tools()

# 将工具转换为 OpenAI 工具格式
tools_dict = {}
for tool in file_tools:
    converted = convert_to_openai_tool(tool)
    tools_dict[converted["function"]["name"]] = converted

llm_witch_tools = llm.bind(tools=list(tools_dict.values()))
chain = prompt | llm_witch_tools | StrOutputParser()

store = {}


def get_session_history(session_id: str) -> FileChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
        print(f"创建会话 {session_id}")
    return FileChatMessageHistory(f"{session_id}.json")


chain_with_history = RunnableWithMessageHistory(
    runnable=chain,
    get_session_history=get_session_history,
    input_messages_key="question",
    history_messages_key="chat_history",
)
chat_session_id = uuid.uuid4()

while True:
    question = input("用户:")
    if str(question) == "exit":
        break
    print("助理:")
    response = chain_with_history.invoke(
        {"question": question},
        config={"configurable": {"session_id": str(chat_session_id)}},
    )

    print(response)
