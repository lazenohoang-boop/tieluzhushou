import shutil
from pathlib import Path

backend_dir = Path(__file__).parent

# 定义文件移动映射: {源文件: 目标目录}
moves = {
    # RAG 相关文件
    'document_loader.py': 'rag',
    'embedding.py': 'rag',
    'milvus_client.py': 'rag',
    'milvus_writer.py': 'rag',
    'parent_chunk_store.py': 'rag',
    'rag_pipeline.py': 'rag',
    'rag_utils.py': 'rag',
    
    # Agent 相关文件
    'agent.py': 'agent',
    'tools.py': 'agent',
    
    # API 相关文件
    'api.py': 'api',
    'schemas.py': 'api',
    
    # Core 核心文件
    'app.py': 'core',
    'database.py': 'core',
    'cache.py': 'core',
    
    # Models 数据模型
    'models.py': 'models',
}

print("开始移动文件...")
for src_file, dest_dir in moves.items():
    src_path = backend_dir / src_file
    dest_path = backend_dir / dest_dir / src_file
    
    if src_path.exists():
        shutil.move(str(src_path), str(dest_path))
        print(f"✓ 移动: {src_file} -> {dest_dir}/")
    else:
        print(f"✗ 不存在: {src_file}")

print("\n文件移动完成！")
