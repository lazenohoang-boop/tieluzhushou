# 项目代码重构指南

## 📋 概述

本项目已完成代码模块化重构，将后端代码按功能分类到不同目录中，使项目结构更清晰、更易维护。

## 🎯 重构目标

- ✅ 清晰的模块划分（RAG、Agent、API、Core、Models）
- ✅ 相关代码集中管理
- ✅ 便于扩展和维护
- ✅ 符合Python最佳实践

## 📁 新的目录结构

```
backend/
├── rag/                      # RAG (检索增强生成) 模块
│   ├── __init__.py
│   ├── document_loader.py    # 文档加载和三层分片
│   ├── embedding.py          # 文本向量化服务(密集+稀疏)
│   ├── milvus_client.py      # Milvus向量数据库客户端
│   ├── milvus_writer.py      # Milvus数据写入工具
│   ├── parent_chunk_store.py # 父级分块PostgreSQL存储
│   ├── rag_pipeline.py       # RAG检索流水线
│   └── rag_utils.py          # RAG工具函数(重排序等)
│
├── agent/                    # Agent (智能体) 模块
│   ├── __init__.py
│   ├── agent.py              # Agent核心逻辑和对话管理
│   └── tools.py              # Agent可用工具(天气、知识库搜索)
│
├── api/                      # API 接口模块
│   ├── __init__.py
│   ├── api.py                # FastAPI路由定义
│   └── schemas.py            # Pydantic数据模型
│
├── core/                     # Core (核心基础设施) 模块
│   ├── __init__.py
│   ├── app.py                # FastAPI应用工厂
│   ├── database.py           # PostgreSQL数据库连接
│   └── cache.py              # Redis缓存服务
│
└── models/                   # Models (数据模型) 模块
    ├── __init__.py
    └── models.py             # SQLAlchemy ORM模型
```

## 🚀 执行重构步骤

### 方式一：使用PowerShell脚本（推荐）

1. **打开PowerShell**，导航到项目根目录：
   ```powershell
   cd "D:\CoderProject\SuperMew-main\SuperMew-main"
   ```

2. **执行文件移动脚本**：
   ```powershell
   .\refactor.ps1
   ```

3. **更新导入路径**：
   ```powershell
   python update_imports.py
   ```

4. **验证重构结果**：
   ```powershell
   python main.py
   ```

### 方式二：手动执行

如果自动脚本遇到问题，可以手动执行以下步骤：

#### 步骤1: 移动文件

在PowerShell中执行：
```powershell
cd "D:\CoderProject\SuperMew-main\SuperMew-main\backend"

# RAG 模块
Move-Item document_loader.py rag/
Move-Item embedding.py rag/
Move-Item milvus_client.py rag/
Move-Item milvus_writer.py rag/
Move-Item parent_chunk_store.py rag/
Move-Item rag_pipeline.py rag/
Move-Item rag_utils.py rag/

# Agent 模块
Move-Item agent.py agent/
Move-Item tools.py agent/

# API 模块
Move-Item api.py api/
Move-Item schemas.py api/

# Core 模块
Move-Item app.py core/
Move-Item database.py core/
Move-Item cache.py core/

# Models 模块
Move-Item models.py models/
```

#### 步骤2: 更新导入路径

参考 `REFACTOR_GUIDE.md` 中的详细说明，手动更新每个文件的import语句。

主要更新规则：
- `from database import` → `from core.database import`
- `from models import` → `from models.models import`
- `from document_loader import` → `from rag.document_loader import`
- `from embedding import` → `from rag.embedding import`
- `from milvus_client import` → `from rag.milvus_client import`
- `from agent import` → `from agent.agent import`
- `from tools import` → `from agent.tools import`
- `from schemas import` → `from api.schemas import`
- `from cache import` → `from core.cache import`

## 🔧 启动应用

重构完成后，使用以下方式启动应用：

```powershell
# 方式1: 使用main.py
python main.py

# 方式2: 直接使用uvicorn
python -m uvicorn backend.core.app:app --reload

# 方式3: 指定host和port
python -m uvicorn backend.core.app:app --host 0.0.0.0 --port 8000 --reload
```

## ✅ 验证清单

重构后请检查以下功能是否正常：

- [ ] 应用能够正常启动
- [ ] 前端页面可以访问
- [ ] 聊天功能正常工作
- [ ] 文档上传功能正常
- [ ] 历史记录功能正常
- [ ] RAG检索功能正常
- [ ] Agent工具调用正常

## 🐛 常见问题

### 问题1: ModuleNotFoundError

**症状**: 启动时提示找不到模块

**解决**: 
1. 确认所有文件已正确移动到对应目录
2. 确认已执行 `update_imports.py` 更新导入路径
3. 检查 `__init__.py` 文件是否存在于每个模块目录

### 问题2: 循环导入错误

**症状**: ImportError: cannot import name 'X' from partially initialized module

**解决**:
1. 检查是否有循环依赖
2. 使用延迟导入（在函数内部import）
3. 重构代码结构避免循环依赖

### 问题3: 数据库表不存在

**症状**: sqlalchemy.exc.NoSuchTableError

**解决**:
1. 删除旧的数据库
2. 重新启动应用，让SQLAlchemy自动创建新表
3. 或者手动运行迁移脚本

## 📝 模块说明

### RAG 模块 (`backend/rag/`)
负责文档处理和检索增强生成的核心逻辑：
- 文档加载和智能分片（三层滑动窗口）
- 文本向量化（密集向量 + BM25稀疏向量）
- Milvus向量数据库操作
- 混合检索和RRF融合
- Auto-merging父子块检索

### Agent 模块 (`backend/agent/`)
实现智能对话代理：
- LangChain Agent创建和管理
- 工具调用逻辑
- 对话历史管理
- 流式响应支持

### API 模块 (`backend/api/`)
提供HTTP接口：
- FastAPI路由定义
- 请求/响应模型
- 会话管理API
- 文档管理API

### Core 模块 (`backend/core/`)
核心基础设施服务：
- FastAPI应用工厂
- 数据库连接池
- Redis缓存
- 中间件配置

### Models 模块 (`backend/models/`)
数据模型定义：
- SQLAlchemy ORM模型
- 数据库表结构
- 关系定义

## 🎉 重构完成

重构完成后，你的项目将拥有更清晰的代码结构，便于后续开发和维护！

如有问题，请参考详细指南：`REFACTOR_GUIDE.md`
