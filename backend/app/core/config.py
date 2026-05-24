"""
应用配置模块
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用信息
    APP_NAME: str = "消防查验大模型"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-here"
    
    # MySQL数据库配置
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "fire_inspection"
    MYSQL_PASSWORD: str = "your-password"
    MYSQL_DATABASE: str = "fire_inspection_db"
    
    @property
    def MYSQL_URL(self) -> str:
        return f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
    
    # Qdrant向量数据库配置
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "fire_code_vectors"
    
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # LLM API配置
    QWEN_API_KEY: Optional[str] = None
    QWEN_BASE_URL: str = "https://dashscope.aliyuncs.com/api/v1"
    HUNYUAN_API_KEY: Optional[str] = None
    KIMI_API_KEY: Optional[str] = None
    
    # 默认使用的模型
    DEFAULT_LLM_MODEL: str = "qwen-max"
    
    # Embedding模型配置
    EMBEDDING_MODEL: str = "BAAI/bge-large-zh-v1.5"
    EMBEDDING_DIMENSION: int = 1024
    
    # Reranker模型配置
    RERANKER_MODEL: str = "BAAI/bge-reranker-large"
    
    # RAG配置
    RAG_TOP_K_SEMANTIC: int = 10
    RAG_TOP_K_KEYWORD: int = 5
    RAG_TOP_K_GRAPH: int = 3
    RAG_TOP_K_FINAL: int = 5
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50
    
    # 性能指标
    MAX_RESPONSE_TIME: float = 3.0  # 秒
    MAX_GENERATION_TIME: float = 10.0  # 秒
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局配置实例
settings = Settings()
