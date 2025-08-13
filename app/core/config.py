from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """应用配置类"""

    # API设置
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "WiseNet"
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "分布式协作检索增强生成系统 - WiseNet"

    # CORS设置
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    # 数据库设置
    DATABASE_URL: str = "postgresql://user:password@localhost/wisenet"
    ASYNC_DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost/wisenet"

    # Redis设置
    REDIS_URL: str = "redis://localhost:6379"

    # 向量数据库设置
    VECTOR_DB_TYPE: str = "milvus"  # milvus, qdrant, faiss
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530

    # AI模型设置
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    LLM_MODEL: str = "gpt-3.5-turbo"  # 或其他兼容模型
    OPENAI_API_KEY: Optional[str] = None

    # 分布式设置
    NODE_ID: str = "node-1"
    CLUSTER_NODES: List[str] = ["localhost:8001", "localhost:8002"]
    ETCD_ENDPOINTS: List[str] = ["localhost:2379"]

    # 安全设置
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # 日志设置
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # 性能设置
    MAX_CONCURRENT_REQUESTS: int = 100
    REQUEST_TIMEOUT: int = 30
    CACHE_TTL: int = 3600

    # 质量控制设置
    MIN_REPUTATION_SCORE: float = 0.5
    MAX_RESULT_COUNT: int = 20
    SIMILARITY_THRESHOLD: float = 0.7

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
