# 项目代码重构完成指南

## 已完成的工作

1. ✅ 创建了模块目录结构：
   - `backend/rag/` - RAG相关功能
   - `backend/agent/` - Agent智能体逻辑
   - `backend/api/` - API路由和Schema
   - `backend/core/` - 核心基础设施
   - `backend/models/` - 数据模型

2. ✅ 创建了各模块的 `__init__.py` 文件

## 需要执行的步骤

### 第一步：移动文件

请在项目根目录执行以下命令（PowerShell）：

```powershell
cd "D:\CoderProject\SuperMew-main\SuperMew-main"
python main.py
```

这将把所有文件移动到对应的模块目录中。

### 第二步：更新导入路径

文件移动后，需要更新所有文件中的导入语句。以下是需要更新的映射关系：

#### 1. backend/core/app.py
```python
# 原来:
import api as api_module
from database import init_db

# 改为:
from api.api import router as api_router
from core.database import init_db

# include_router 也要改:
app.include_router(api_router)
```

#### 2. backend/api/api.py
```python
# 原来:
from agent import chat_with_agent, chat_with_agent_stream, storage
from document_loader import DocumentLoader
from embedding import EmbeddingService
from milvus_client import MilvusManager
from milvus_writer import MilvusWriter
from parent_chunk_store import ParentChunkStore
from schemas import (...)

# 改为:
from agent.agent import chat_with_agent, chat_with_agent_stream, storage
from rag.document_loader import DocumentLoader
from rag.embedding import EmbeddingService
from rag.milvus_client import MilvusManager
from rag.milvus_writer import MilvusWriter
from rag.parent_chunk_store import ParentChunkStore
from api.schemas import (...)
```

#### 3. backend/agent/agent.py
```python
# 原来:
from tools import get_current_weather, search_knowledge_base, ...
from cache import cache
from database import SessionLocal
from models import ChatSession, ChatMessage

# 改为:
from agent.tools import get_current_weather, search_knowledge_base, ...
from core.cache import cache
from core.database import SessionLocal
from models.models import ChatSession, ChatMessage
```

#### 4. backend/agent/tools.py
```python
# 原来:
from rag_pipeline import RAGPipeline
from embedding import EmbeddingService
from milvus_client import MilvusManager
from parent_chunk_store import ParentChunkStore

# 改为:
from rag.rag_pipeline import RAGPipeline
from rag.embedding import EmbeddingService
from rag.milvus_client import MilvusManager
from rag.parent_chunk_store import ParentChunkStore
```

#### 5. backend/rag/rag_pipeline.py
```python
# 原来:
from embedding import EmbeddingService
from milvus_client import MilvusManager
from parent_chunk_store import ParentChunkStore
from rag_utils import ...

# 改为:
from rag.embedding import EmbeddingService
from rag.milvus_client import MilvusManager
from rag.parent_chunk_store import ParentChunkStore
from rag.rag_utils import ...
```

#### 6. backend/rag/milvus_writer.py
```python
# 原来:
from embedding import EmbeddingService
from milvus_client import MilvusManager

# 改为:
from rag.embedding import EmbeddingService
from rag.milvus_client import MilvusManager
```

#### 7. backend/rag/parent_chunk_store.py
```python
# 原来:
from database import SessionLocal
from models import ParentChunk

# 改为:
from core.database import SessionLocal
from models.models import ParentChunk
```

#### 8. backend/core/database.py
```python
# 原来:
def init_db() -> None:
    import models  # noqa: F401
    Base.metadata.create_all(bind=engine)

# 改为:
def init_db() -> None:
    from models.models import ChatSession, ChatMessage, ParentChunk  # noqa: F401
    Base.metadata.create_all(bind=engine)
```

#### 9. backend/core/cache.py (如果有导入其他模块)
检查是否有需要更新的导入

### 第三步：验证

启动应用测试：
```powershell
cd "D:\CoderProject\SuperMew-main\SuperMew-main"
python -m uvicorn backend.core.app:app --reload
```

## 新的目录结构

```
backend/
├── rag/                      # RAG 模块
│   ├── __init__.py
│   ├── document_loader.py    # 文档加载和分片
│   ├── embedding.py          # 文本向量化
│   ├── milvus_client.py      # Milvus向量数据库客户端
│   ├── milvus_writer.py      # Milvus写入工具
│   ├── parent_chunk_store.py # 父级分块存储
│   ├── rag_pipeline.py       # RAG流水线
│   └── rag_utils.py          # RAG工具函数
│
├── agent/                    # Agent 模块
│   ├── __init__.py
│   ├── agent.py              # Agent核心逻辑
│   └── tools.py              # Agent工具
│
├── api/                      # API 模块
│   ├── __init__.py
│   ├── api.py                # FastAPI路由
│   └── schemas.py            # Pydantic Schema
│
├── core/                     # 核心基础设施
│   ├── __init__.py
│   ├── app.py                # FastAPI应用工厂
│   ├── database.py           # 数据库连接
│   └── cache.py              # Redis缓存
│
└── models/                   # 数据模型
    ├── __init__.py
    └── models.py             # SQLAlchemy模型
```

## 优势

1. **清晰的模块划分** - 每个功能模块独立
2. **易于维护** - 相关代码放在一起
3. **便于扩展** - 新增功能时知道放在哪里
4. **符合Python最佳实践** - 模块化组织代码
