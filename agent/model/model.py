import os

os.environ["NO_PROXY"] = "101.43.110.4"

from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

llm = ChatOllama(model="fast-qwen", base_url="http://100.115.255.121:11434")
api_key = os.getenv("QWEN_API_KEY")
qwen_llm = ChatOpenAI(
    model="qwen3.5-flash",  # 这里填写你在百炼上想用的模型名称，如 qwen-turbo, qwen-max, qwen-plus
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    temperature=0.7,
)
deepseek_llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
    temperature=0.7,
)