import os

os.environ["NO_PROXY"] = "localhost,127.0.0.1"

from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

llm = ChatOllama(model="qwen3:4b", base_url="http://localhost:11434")
api_key = os.getenv("QWEN_API_KEY")
qwen_llm = ChatOpenAI(
    model="qwen3.5-flash",  # 这里填写你在百炼上想用的模型名称，如 qwen-turbo, qwen-max, qwen-plus
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    temperature=0.7,
)
