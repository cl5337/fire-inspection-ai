"""
向量数据库服务 - Qdrant
"""
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, 
    Filter, FieldCondition, MatchValue
)
from typing import List, Dict, Optional, Tuple
import numpy as np
from app.core.config import settings


class VectorStoreService:
    """向量存储服务"""
    
    def __init__(self):
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT
        )
        self.collection_name = settings.QDRANT_COLLECTION
        self.vector_size = settings.EMBEDDING_DIMENSION
        
    def create_collection(self) -> bool:
        """创建向量集合"""
        try:
            # 检查集合是否已存在
            collections = self.client.get_collections()
            collection_names = [c.name for c in collections.collections]
            
            if self.collection_name in collection_names:
                print(f"Collection '{self.collection_name}' already exists")
                return True
            
            # 创建新集合
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE
                )
            )
            print(f"Collection '{self.collection_name}' created successfully")
            return True
        except Exception as e:
            print(f"Error creating collection: {e}")
            return False
    
    def upsert_vectors(
        self, 
        ids: List[str],
        vectors: List[List[float]], 
        payloads: List[Dict]
    ) -> bool:
        """
        插入或更新向量
        
        Args:
            ids: 唯一标识符列表
            vectors: 向量列表
            payloads: 元数据列表
        """
        try:
            points = [
                PointStruct(
                    id=id_,
                    vector=vector,
                    payload=payload
                )
                for id_, vector, payload in zip(ids, vectors, payloads)
            ]
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            return True
        except Exception as e:
            print(f"Error upserting vectors: {e}")
            return False
    
    def search(
        self, 
        query_vector: List[float], 
        top_k: int = 10,
        filter_conditions: Optional[Dict] = None
    ) -> List[Dict]:
        """
        向量相似度搜索
        
        Args:
            query_vector: 查询向量
            top_k: 返回结果数量
            filter_conditions: 过滤条件
            
        Returns:
            搜索结果列表
        """
        try:
            # 构建过滤条件
            query_filter = None
            if filter_conditions:
                must_conditions = []
                for key, value in filter_conditions.items():
                    must_conditions.append(
                        FieldCondition(
                            key=key,
                            match=MatchValue(value=value)
                        )
                    )
                if must_conditions:
                    query_filter = Filter(must=must_conditions)
            
            # 执行搜索
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                query_filter=query_filter
            )
            
            # 格式化结果
            formatted_results = []
            for result in results:
                formatted_results.append({
                    "id": result.id,
                    "score": result.score,
                    "payload": result.payload
                })
            
            return formatted_results
        except Exception as e:
            print(f"Error searching vectors: {e}")
            return []
    
    def delete_vectors(self, ids: List[str]) -> bool:
        """删除向量"""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=ids
            )
            return True
        except Exception as e:
            print(f"Error deleting vectors: {e}")
            return False
    
    def get_collection_info(self) -> Dict:
        """获取集合信息"""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": info.name,
                "vectors_count": info.vectors_count,
                "status": info.status
            }
        except Exception as e:
            print(f"Error getting collection info: {e}")
            return {}


# 全局向量存储服务实例
vector_store = VectorStoreService()
