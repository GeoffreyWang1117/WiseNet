"""
WiseNet (CollectiveRAG) - API密钥管理路由
"""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging

# 设置日志
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/keys", tags=["API Keys Management"])


class APIKeyRequest(BaseModel):
    """API密钥请求模型"""

    provider: str
    api_key: str


class APIKeyResponse(BaseModel):
    """API密钥响应模型"""

    success: bool
    message: str
    providers: Optional[List[Dict]] = None


class TestAPIRequest(BaseModel):
    """测试API请求模型"""

    provider: str
    model: str


@router.post("/save", response_model=APIKeyResponse)
async def save_api_key(request: APIKeyRequest, http_request: Request):
    """保存API密钥"""
    try:
        # 获取集群实例
        cluster = getattr(http_request.app.state, "cluster", None)
        if not cluster or not hasattr(cluster, "api_key_manager"):
            raise HTTPException(status_code=500, detail="API管理器未初始化")

        # 保存API密钥
        success = cluster.api_key_manager.save_api_key(
            request.provider, request.api_key
        )

        if success:
            # 尝试添加外部API节点
            if hasattr(cluster, "external_api_client"):
                models = cluster.external_api_client.get_available_models(
                    request.provider
                )
                for model in models[:2]:  # 限制添加的模型数量
                    cluster.add_external_api_node(request.provider, model)

            return APIKeyResponse(
                success=True, message=f"API密钥已安全保存并启用 {request.provider} 服务"
            )
        else:
            raise HTTPException(status_code=500, detail="API密钥保存失败")

    except Exception as e:
        logger.error(f"保存API密钥失败: {e}")
        raise HTTPException(status_code=500, detail=f"保存失败: {str(e)}")


@router.delete("/{provider}")
async def remove_api_key(provider: str, request: Request):
    """删除API密钥"""
    try:
        cluster = getattr(request.app.state, "cluster", None)
        if not cluster or not hasattr(cluster, "api_key_manager"):
            raise HTTPException(status_code=500, detail="API管理器未初始化")

        # 移除外部API节点
        if hasattr(cluster, "external_nodes"):
            nodes_to_remove = [
                node_id
                for node_id in cluster.external_nodes.keys()
                if node_id.startswith(f"external_{provider}_")
            ]
            for node_id in nodes_to_remove:
                del cluster.external_nodes[node_id]

        # 删除API密钥
        success = cluster.api_key_manager.remove_api_key(provider)

        return APIKeyResponse(
            success=success, message=f"已移除 {provider} API密钥和相关节点"
        )

    except Exception as e:
        logger.error(f"删除API密钥失败: {e}")
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.get("/providers", response_model=List[Dict])
async def get_providers(request: Request):
    """获取所有可用的API服务商"""
    try:
        cluster = getattr(request.app.state, "cluster", None)
        if not cluster or not hasattr(cluster, "get_available_providers"):
            return []

        return cluster.get_available_providers()

    except Exception as e:
        logger.error(f"获取服务商信息失败: {e}")
        return []


@router.post("/test", response_model=APIKeyResponse)
async def test_api_connection(request: TestAPIRequest, http_request: Request):
    """测试API连接"""
    try:
        cluster = getattr(http_request.app.state, "cluster", None)
        if not cluster or not hasattr(cluster, "external_api_client"):
            raise HTTPException(status_code=500, detail="外部API客户端未初始化")

        # 测试连接
        success = await cluster.external_api_client.test_api_connection(
            request.provider, request.model
        )

        return APIKeyResponse(
            success=success,
            message=(
                "连接测试成功" if success else "连接测试失败，请检查API密钥和网络连接"
            ),
        )

    except Exception as e:
        logger.error(f"API连接测试失败: {e}")
        return APIKeyResponse(success=False, message=f"测试失败: {str(e)}")


@router.get("/status")
async def get_api_status(request: Request):
    """获取API配置状态"""
    try:
        cluster = getattr(request.app.state, "cluster", None)
        if not cluster:
            return {"configured_providers": [], "external_nodes": 0}

        configured_providers = []
        if hasattr(cluster, "api_key_manager"):
            configured_providers = cluster.api_key_manager.list_providers()

        external_nodes = 0
        if hasattr(cluster, "external_nodes"):
            external_nodes = len(cluster.external_nodes)

        return {
            "configured_providers": configured_providers,
            "external_nodes": external_nodes,
            "api_management_available": hasattr(cluster, "api_key_manager"),
        }

    except Exception as e:
        logger.error(f"获取API状态失败: {e}")
        return {"error": str(e)}
