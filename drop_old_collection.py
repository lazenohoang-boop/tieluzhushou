"""删除旧的 Milvus 集合（用于修复维度不匹配问题）"""
from pymilvus import MilvusClient

def drop_old_collection():
    client = MilvusClient(uri="http://127.0.0.1:19530")
    
    collection_name = "embeddings_collection"
    
    if client.has_collection(collection_name):
        print(f"正在删除旧集合: {collection_name}...")
        client.drop_collection(collection_name)
        print("✓ 旧集合已删除！")
        print("现在可以重新上传文件，系统会自动创建 1024 维的新集合")
    else:
        print(f"集合 {collection_name} 不存在，无需删除")

if __name__ == "__main__":
    try:
        drop_old_collection()
    except Exception as e:
        print(f"错误: {e}")
