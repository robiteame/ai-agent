from langchain_ollama import ChatOllama

# 4060 那台电脑的 IP
OLLAMA_HOST = "http://localhost:11434"

llm = ChatOllama(
    model="glm-5:cloud",
    base_url=OLLAMA_HOST,
    temperature=0.6,
)

for chunk in llm.stream("你是什么模型?"):
    print(chunk.content, end="",flush=True)