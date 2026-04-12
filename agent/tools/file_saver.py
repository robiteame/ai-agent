import json
import uuid
from datetime import datetime
from typing import Sequence, Any, Optional
from pathlib import Path

from langgraph.checkpoint.base import BaseCheckpointSaver, Checkpoint, CheckpointMetadata, ChannelVersions
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import CheckpointTuple
import os

# 延迟导入，避免循环依赖
# from agent.tools.smart_memory_extractor import SmartMemoryExtractor


class MemoryItem:
    """记忆项数据结构"""
    def __init__(self, content: str, category: str = "general", 
                 importance: float = 0.5, timestamp: str = None, metadata: dict = None):
        self.id = str(uuid.uuid4())
        self.content = content
        self.category = category  # general, user_info, preference, fact, etc.
        self.importance = importance  # 0-1
        self.timestamp = timestamp or datetime.now().isoformat()
        self.metadata = metadata or {}
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "category": self.category,
            "importance": self.importance,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MemoryItem':
        item = cls(
            content=data["content"],
            category=data.get("category", "general"),
            importance=data.get("importance", 0.5),
            timestamp=data.get("timestamp"),
            metadata=data.get("metadata", {})
        )
        item.id = data.get("id", item.id)
        return item


class FileSaver(BaseCheckpointSaver[str]):
    """基于文件的检查点保存器，支持记忆系统"""
    
    ChannelVersions = dict[str, str | int | float]
    
    def __init__(self, file_path: str, memory_dir: str = None, use_smart_extraction: bool = False):
        super().__init__()
        self.file_path = file_path
        self.memory_dir = memory_dir or os.path.join(os.path.dirname(file_path), "memories")
        self.use_smart_extraction = use_smart_extraction
        
        # 初始化智能记忆提取器（延迟导入）
        if self.use_smart_extraction:
            try:
                from agent.tools.smart_memory_extractor import SmartMemoryExtractor
                self.memory_extractor = SmartMemoryExtractor()
            except Exception as e:
                print(f"警告: 无法加载智能记忆提取器: {e}")
                self.use_smart_extraction = False
        
        # 确保目录存在
        dir_name = os.path.dirname(self.file_path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name, exist_ok=True)
        
        if not os.path.exists(self.memory_dir):
            os.makedirs(self.memory_dir, exist_ok=True)
        
        # 内存中的记忆缓存
        self.memories: list[MemoryItem] = []
        self._load_memories()
    
    def _get_memory_file(self, thread_id: str) -> str:
        """获取线程的记忆文件路径"""
        return os.path.join(self.memory_dir, f"{thread_id}.json")
    
    def _load_memories(self, thread_id: str = None) -> None:
        """加载记忆"""
        if thread_id:
            memory_file = self._get_memory_file(thread_id)
            if os.path.exists(memory_file):
                try:
                    with open(memory_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        self.memories = [MemoryItem.from_dict(m) for m in data.get("memories", [])]
                except Exception as e:
                    print(f"加载记忆失败: {e}")
        else:
            # 加载所有记忆（用于调试）
            self.memories = []
            for filename in os.listdir(self.memory_dir):
                if filename.endswith(".json"):
                    filepath = os.path.join(self.memory_dir, filename)
                    try:
                        with open(filepath, "r", encoding="utf-8") as f:
                            data = json.load(f)
                            self.memories.extend([MemoryItem.from_dict(m) for m in data.get("memories", [])])
                    except Exception as e:
                        print(f"加载记忆文件 {filename} 失败: {e}")
    
    def _save_memories(self, thread_id: str) -> None:
        """保存记忆到文件"""
        memory_file = self._get_memory_file(thread_id)
        try:
            data = {
                "thread_id": thread_id,
                "updated_at": datetime.now().isoformat(),
                "memories": [m.to_dict() for m in self.memories]
            }
            with open(memory_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存记忆失败: {e}")
    
    def add_memory(self, content: str, category: str = "general", 
                   importance: float = 0.5, thread_id: str = None, 
                   metadata: dict = None) -> str:
        """添加新记忆"""
        memory = MemoryItem(
            content=content,
            category=category,
            importance=importance,
            metadata=metadata
        )
        self.memories.append(memory)
        
        # 如果提供了 thread_id，立即保存
        if thread_id:
            self._save_memories(thread_id)
        
        return memory.id
    
    def search_memories(self, query: str = None, category: str = None, 
                       limit: int = 10, min_importance: float = 0.0) -> list[MemoryItem]:
        """搜索记忆"""
        results = self.memories
        
        # 按类别过滤
        if category:
            results = [m for m in results if m.category == category]
        
        # 按重要性过滤
        results = [m for m in results if m.importance >= min_importance]
        
        # 简单关键词搜索
        if query:
            query_lower = query.lower()
            results = [
                m for m in results 
                if query_lower in m.content.lower() or 
                   query_lower in m.category.lower()
            ]
        
        # 按重要性排序并限制数量
        results = sorted(results, key=lambda m: m.importance, reverse=True)[:limit]
        
        return results
    
    def get_relevant_memories(self, context: str, limit: int = 5) -> str:
        """获取与当前上下文相关的记忆"""
        # 简单的关键词匹配
        memories = self.search_memories(query=context, limit=limit, min_importance=0.3)
        
        if not memories:
            return ""
        
        # 格式化为可读文本
        memory_texts = []
        for i, memory in enumerate(memories, 1):
            memory_texts.append(f"{i}. [{memory.category}] {memory.content}")
        
        return "\n".join(memory_texts)
    
    def extract_and_save_memories(self, conversation: str, thread_id: str) -> list[str]:
        """从对话中提取并保存重要信息"""
        extracted_memories = []
        
        if self.use_smart_extraction:
            # 使用智能提取器
            try:
                from agent.tools.smart_memory_extractor import SmartMemoryExtractor
                extractor = SmartMemoryExtractor()
                result = extractor.extract_with_fallback(conversation)
                
                for memory_data in result.memories:
                    memory_id = self.add_memory(
                        content=memory_data.content,
                        category=memory_data.category,
                        importance=memory_data.importance,
                        thread_id=thread_id,
                        metadata={
                            "confidence": memory_data.confidence,
                            "reasoning": memory_data.reasoning,
                            "extracted_by": "smart_extractor"
                        }
                    )
                    extracted_memories.append(memory_id)
                    
            except Exception as e:
                print(f"智能提取失败，使用规则方法: {e}")
                extracted_memories = self._rule_based_extraction(conversation, thread_id)
        else:
            # 使用规则-based 提取
            extracted_memories = self._rule_based_extraction(conversation, thread_id)
        
        return extracted_memories
    
    def _rule_based_extraction(self, conversation: str, thread_id: str) -> list[str]:
        """基于规则的记忆提取（简化版本）"""
        import re
        extracted_memories = []
        
        # 提取名字 - 更精确的模式
        name_patterns = [
            r"我叫([^，,。!！]+)",
            r"我是([^，,。!！]+?)(?:，|,|。|!|！|$)",
            r"my name is ([^\s.]+)",
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, conversation, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # 过滤掉太长的匹配（可能不是名字）
                if len(name) > 0 and len(name) < 10 and not any(kw in name for kw in ['一名', '一个', '软件']):
                    memory_id = self.add_memory(
                        content=f"用户的名字是 {name}",
                        category="user_info",
                        importance=0.9,
                        thread_id=thread_id,
                        metadata={"type": "name", "extracted_by": "rule_based"}
                    )
                    extracted_memories.append(memory_id)
                    break  # 只提取第一个匹配的名字
        
        return extracted_memories

    def get_tuple(self, config: RunnableConfig) -> Optional[CheckpointTuple]:
        """获取检查点元组"""
        thread_id = config.get("configurable", {}).get("thread_id", "default")
        checkpoint_file = self.file_path.replace(".txt", f"_{thread_id}.json")
        
        if not os.path.exists(checkpoint_file):
            return None
        
        try:
            with open(checkpoint_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            checkpoint = data.get("checkpoint", {})
            metadata = data.get("metadata", {})
            parent_config = data.get("parent_config")
            
            # 加载该线程的记忆
            self._load_memories(thread_id)
            
            return CheckpointTuple(
                config=config,
                checkpoint=checkpoint,
                metadata=metadata,
                parent_config=parent_config
            )
        except Exception as e:
            print(f"获取检查点失败: {e}")
            return None
    
    def put(
        self,
        config: RunnableConfig,
        checkpoint: Checkpoint,
        metadata: CheckpointMetadata,
        new_versions: ChannelVersions,
    ) -> RunnableConfig:
        """保存检查点"""
        thread_id = config.get("configurable", {}).get("thread_id", "default")
        checkpoint_file = self.file_path.replace(".txt", f"_{thread_id}.json")
        
        try:
            data = {
                "thread_id": thread_id,
                "checkpoint": checkpoint,
                "metadata": metadata,
                "parent_config": config,
                "versions": new_versions,
                "saved_at": datetime.now().isoformat()
            }
            
            with open(checkpoint_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            
            # 保存记忆
            self._save_memories(thread_id)
            
            return config
        except Exception as e:
            print(f"保存检查点失败: {e}")
            raise

    def put_writes(
        self,
        config: RunnableConfig,
        writes: Sequence[tuple[str, Any]],
        task_id: str,
        task_path: str = "",
    ) -> None:
        """保存写入操作"""
        # 可以在这里处理额外的写入逻辑
        pass

    async def aget_tuple(self, config: RunnableConfig) -> Optional[CheckpointTuple]:
        """异步获取检查点元组"""
        return self.get_tuple(config)

        
if __name__ == "__main__":
    # 测试记忆系统
    file_path = "./agent/.temp/checkpoint.txt"
    saver = FileSaver(file_path)
    
    # 测试添加记忆
    thread_id = "test_thread_1"
    
    print("=== 测试记忆系统 ===\n")
    
    # 添加一些测试记忆
    saver.add_memory("用户叫谁阿婶", "user_info", 0.9, thread_id)
    saver.add_memory("用户喜欢编程", "preference", 0.7, thread_id)
    saver.add_memory("用户使用 Python 开发", "fact", 0.8, thread_id)
    saver.add_memory("今天是晴天", "general", 0.3, thread_id)
    
    print("1. 所有记忆:")
    for memory in saver.memories:
        print(f"   - [{memory.category}] {memory.content} (重要性: {memory.importance})")
    
    print("\n2. 搜索'用户'相关记忆:")
    results = saver.search_memories(query="用户", limit=5)
    for memory in results:
        print(f"   - {memory.content}")
    
    print("\n3. 获取用户信息类记忆:")
    user_info = saver.search_memories(category="user_info")
    for memory in user_info:
        print(f"   - {memory.content}")
    
    print("\n4. 获取相关记忆用于上下文:")
    context = "我想了解用户的背景"
    relevant = saver.get_relevant_memories(context, limit=3)
    print(relevant if relevant else "   没有找到相关记忆")
    
    print("\n5. 从对话中提取记忆:")
    conversation = "你好，我叫李四，我是一名软件工程师"
    extracted = saver.extract_and_save_memories(conversation, thread_id)
    print(f"   提取了 {len(extracted)} 条记忆")
    
    print("\n6. 提取后的所有记忆:")
    for memory in saver.memories:
        print(f"   - [{memory.category}] {memory.content}")
    
    print("\n=== 测试完成 ===")
