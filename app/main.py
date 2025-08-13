from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from app.core.config import settings
from app.core.database import engine, Base
from app.api.routes import query, nodes, reputation
from app.services.collective_router import CollectiveRouter
from app.services.knowledge_node import KnowledgeNode


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    await init_database()
    await init_collective_system()
    yield
    # 关闭时清理


app = FastAPI(
    title="WiseNet (CollectiveRAG) API",
    description="分布式协作检索增强生成系统",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由注册
app.include_router(query.router, prefix="/api/v1/query", tags=["query"])
app.include_router(nodes.router, prefix="/api/v1/nodes", tags=["nodes"])
app.include_router(reputation.router, prefix="/api/v1/reputation", tags=["reputation"])


@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "message": "Welcome to WiseNet (CollectiveRAG) API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy", "service": "WiseNet (CollectiveRAG)"}


async def init_database():
    """初始化数据库"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def init_collective_system():
    """初始化分布式系统组件"""
    # 这里初始化分布式路由器和知识节点
    pass


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
