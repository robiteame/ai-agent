import uuid

from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_community.chat_message_histories import ChatMessageHistory, FileChatMessageHistory
from langchain_core.runnables import RunnableWithMessageHistory

from agent.model.model import llm, qwen_llm
from agent.prompts.multi_chat_prompts import prompt

chain = prompt | llm | StrOutputParser()

store = {}

def get_session_history( session_id :str)-> FileChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
        print(f"创建会话 {session_id}")
    return FileChatMessageHistory(f"{session_id}.json")

chain_with_history = RunnableWithMessageHistory(
    runnable=chain,
    get_session_history=get_session_history,
    input_messages_key="question",
    history_messages_key="chat_history"
)
chat_session_id = uuid.uuid4()

while  True:
    question = input("请输入问题：")
    if str(question) == "exit":
        break

    response = chain_with_history.invoke(
        {"question": question},
        config={"configurable": {"session_id": str(chat_session_id)}}
    )
    print(response)

