"""
Embedding服务
"""
from sentence_transformers import SentenceTransformer
from typing import List
import numpy as np
from app.core.config import settings


class EmbeddingService:
    """文本嵌入服务"""
    
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._model is None:
            print(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            print("Embedding model loaded successfully")
    
    def encode(self, texts: List[str]) -> List[List[float]]:
        """
        将文本编码为向量
        
        Args:
            texts: 文本列表
            
        Returns:
            向量列表
        """
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = self._model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        
        return embeddings.tolist()
    
    def encode_single(self, text: str) -> List[float]:
        """
        将单个文本编码为向量
        
        Args:
            text: 文本
            
        Returns:
            向量
        """
        return self.encode([text])[0]


# 全局Embedding服务实例
embedding_service = EmbeddingService()
