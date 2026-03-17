# 联网搜索Agent实现指南

## 概述
本项目实现了具备联网搜索能力的测试Agent，能够：
- 识别需要实时信息的查询
- 执行网络搜索
- 将搜索结果整合到对话上下文中
- 在后续对话中引用已存储的搜索结果

## 核心功能

### 1. 搜索引擎集成
```python
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper

@tool
def internet_search(query: str) -> str:
    """
    搜索互联网以获取最新的信息和数据
    使用DuckDuckGo避免需要API密钥
    """
    search = DuckDuckGoSearchAPIWrapper()
    results = search.run(query)
    return results
```

### 2. 上下文管理
```python
from langchain.memory import ConversationBufferMemory

# 设置记忆组件以保持对话上下文
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
```

### 3. 智能代理构建
```python
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# 创建代理提示
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个具备联网搜索能力的智能助手。你可以通过搜索互联网获取最新信息并将其整合到对话中。"),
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
```

## 实现细节

### 环境依赖
```bash
pip install duckduckgo-search
pip install langchain langchain-community
pip install langchain-openai  # 或其他LLM提供者
pip install python-dotenv
```

### 环境变量配置
在`.env`文件中配置：
```env
QWEN_API_KEY=your_api_key_here  # 如果使用百炼平台
```

### Agent架构设计

#### 1. 搜索决策逻辑
Agent能够智能判断何时需要联网搜索：
- 实时信息查询（天气、新闻、股票等）
- 最新动态查询
- 时间敏感信息查询

#### 2. 上下文整合机制
- 搜索结果自动添加到对话历史
- 支持长期上下文记忆
- 结构化信息存储

#### 3. 工具集整合
Agent不仅支持搜索，还整合了项目中的其他工具：
- 数学计算工具
- 天气查询工具
- 文件管理工具
- Python代码执行工具

## 测试场景

### 场景1: 单独搜索测试
```python
# 测试搜索功能
query = "今天成都的天气"
result = agent.search_and_add_context(query)
```

### 场景2: 综合查询测试
```python
# 测试综合能力
query = "成都今天的天气如何？另外计算一下30度华氏温度转摄氏温度是多少？"
response = agent.chat(query)
```

### 场景3: 复杂任务测试
```python
# 测试复杂任务
query = "帮我搜索目前最受欢迎的AI框架，对比它们的特点，然后用Python代码总结成表格形式"
response = agent.chat(query)
```

## 运行方法

### 方法1: 运行基础搜索测试
```bash
python web_search_agent.py
```

### 方法2: 运行综合测试
```bash
python comprehensive_test_agent.py
```

### 方法3: 运行连通性测试
```bash
python test_agent_connectivity.py
```

## 技术特点

### 1. 实时信息获取
- 能够获取最新信息
- 支持多种搜索查询
- 智能结果筛选

### 2. 上下文保持
- 对话历史完整保存
- 搜索结果持续可用
- 跨轮次信息引用

### 3. 多模态工具集成
- 搜索工具
- 计算工具
- 文件工具
- 天气工具
- 代码执行工具

## 验证方式

### 自动化测试
- 搜索功能验证
- 工具调用验证
- 上下文完整性验证
- 响应准确性验证

### 人工测试
- 对话流程测试
- 边界情况测试
- 错误处理测试
- 性能压力测试

## 优势

1. **智能搜索触发**: 自动识别需要实时信息的查询
2. **上下文一致性**: 搜索结果融入对话上下文
3. **多工具协同**: 结合项目原有工具功能
4. **易扩展**: 可轻松添加新工具和功能
5. **错误处理**: 完善的异常处理机制

## 使用场景

- 问答系统
- 个人助理
- 研究助手
- 信息检索系统
- 智能客服系统

## 代码位置

- `web_search_agent.py` - 基础联网搜索Agent
- `comprehensive_test_agent.py` - 综合测试Agent
- `test_agent_connectivity.py` - 连通性测试脚本
- `conceptual_agent_demo.py` - 概念演示（替代实现）

该Agent实现展示了如何构建具备联网搜索能力的智能对话系统，通过智能的上下文管理和工具集成，实现了信息的动态获取和整合。