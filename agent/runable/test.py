from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnableBranch
from agent.model.model import deepseek_llm
from app.common import chatPrompt_template

branch1 = RunnableLambda(lambda x: x + 1)
branch2 = RunnableLambda(lambda x: x - 1)
default_branch = RunnableLambda(lambda x: x)

to_int = RunnableLambda(lambda x: int(x.strip()) if isinstance(x, str) else int(x.content.strip()))

chain = deepseek_llm | StrOutputParser() | to_int | RunnableBranch(
    (lambda x: x > 0, branch1),
    (lambda x: x < 0, branch2),
    default_branch
)
print(chain.invoke("随便输出一个整数，不要废话只说数字!"))
