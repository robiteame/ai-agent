# AI Agent 开发环境

## 快速开始

### 使用 uv 管理环境（推荐）

#### 前置要求
- 安装 uv: `pip install uv` 或 `curl -LsSf https://astral.sh/uv/install.sh | sh`

#### 安装依赖
```bash
# 同步依赖并创建虚拟环境
uv sync

# 激活虚拟环境
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Windows CMD
.venv\Scripts\activate.bat
# macOS/Linux
source .venv/bin/activate
```

### 使用 conda（可选）
```bash
conda env create -f environment.yml  # 如果有 environment.yml
conda activate agent
```

## 项目结构
- `ollama_example.py` - Ollama 本地模型调用示例
- `dashscope_example.py` - 阿里百炼模型调用示例
- `langgraph_agent.py` - LangGraph Agent 示例

## 使用前准备

### 1. Ollama
- 下载安装 Ollama: https://ollama.com
- 启动服务: `ollama serve`
- 下载模型: `ollama pull llama3.2`

### 2. 阿里百炼
- 在阿里云控制台开通百炼服务
- 获取 API Key 并填入 `dashscope_example.py`

## 运行示例
```bash
python ollama_example.py
python dashscope_example.py
python langgraph_agent.py
```

## UV 常用命令

### 依赖管理
```bash
# 同步依赖（安装或更新）
uv sync

# 添加新依赖
uv add <package-name>

# 添加开发依赖
uv add --dev <package-name>

# 移除依赖
uv remove <package-name>

# 更新依赖
uv lock --upgrade
```

### 运行命令
```bash
# 在虚拟环境中运行命令
uv run python script.py

# 直接运行（uv 会自动创建环境）
uv run python ollama_example.py
```

### 环境管理
```bash
# 查看 Python 版本
uv python list

# 安装特定 Python 版本
uv python install 3.11

# 锁定 Python 版本
uv python pin 3.13
```
# multi_agent
