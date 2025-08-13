from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import NodeInfo, NodeStatistics, ClusterStatus
from app.services.node_manager import NodeManager
from app.core.database import get_db

router = APIRouter()


@router.get("/", response_model=List[NodeInfo])
async def list_nodes(
    status: str = None,
    node_type: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    获取知识节点列表
    
    - **status**: 过滤节点状态 (active/inactive/maintenance)
    - **node_type**: 过滤节点类型 (general/expert/academic)
    """
    try:
        node_manager = NodeManager(db)
        nodes = await node_manager.list_nodes(status=status, node_type=node_type)
        return nodes
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取节点列表失败: {str(e)}")


@router.get("/{node_id}", response_model=NodeInfo)
async def get_node(
    node_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    获取特定节点信息
    
    - **node_id**: 节点ID
    """
    try:
        node_manager = NodeManager(db)
        node = await node_manager.get_node(node_id)
        
        if not node:
            raise HTTPException(status_code=404, detail="节点不存在")
            
        return node
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取节点失败: {str(e)}")


@router.post("/{node_id}/register")
async def register_node(
    node_id: str,
    node_info: NodeInfo,
    db: AsyncSession = Depends(get_db)
):
    """
    注册新的知识节点
    
    - **node_id**: 节点ID
    - **node_info**: 节点信息
    """
    try:
        node_manager = NodeManager(db)
        
        # 检查节点是否已存在
        existing_node = await node_manager.get_node(node_id)
        if existing_node:
            raise HTTPException(status_code=409, detail="节点已存在")
        
        # 注册节点
        registered_node = await node_manager.register_node(node_id, node_info)
        
        return {
            "message": "节点注册成功",
            "node_id": node_id,
            "status": "registered"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"节点注册失败: {str(e)}")


@router.put("/{node_id}")
async def update_node(
    node_id: str,
    node_info: NodeInfo,
    db: AsyncSession = Depends(get_db)
):
    """
    更新节点信息
    
    - **node_id**: 节点ID
    - **node_info**: 更新的节点信息
    """
    try:
        node_manager = NodeManager(db)
        
        updated_node = await node_manager.update_node(node_id, node_info)
        
        if not updated_node:
            raise HTTPException(status_code=404, detail="节点不存在")
            
        return {
            "message": "节点更新成功",
            "node_id": node_id,
            "status": "updated"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"节点更新失败: {str(e)}")


@router.delete("/{node_id}")
async def deregister_node(
    node_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    注销节点
    
    - **node_id**: 节点ID
    """
    try:
        node_manager = NodeManager(db)
        
        success = await node_manager.deregister_node(node_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="节点不存在")
            
        return {
            "message": "节点注销成功",
            "node_id": node_id,
            "status": "deregistered"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"节点注销失败: {str(e)}")


@router.get("/{node_id}/statistics", response_model=NodeStatistics)
async def get_node_statistics(
    node_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    获取节点统计信息
    
    - **node_id**: 节点ID
    """
    try:
        node_manager = NodeManager(db)
        
        statistics = await node_manager.get_node_statistics(node_id)
        
        if not statistics:
            raise HTTPException(status_code=404, detail="节点不存在")
            
        return statistics
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.post("/{node_id}/heartbeat")
async def node_heartbeat(
    node_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    节点心跳检测
    
    - **node_id**: 节点ID
    """
    try:
        node_manager = NodeManager(db)
        
        success = await node_manager.update_heartbeat(node_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="节点不存在")
            
        return {
            "message": "心跳更新成功",
            "node_id": node_id,
            "timestamp": "now"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"心跳更新失败: {str(e)}")


@router.get("/cluster/status", response_model=ClusterStatus)
async def get_cluster_status(db: AsyncSession = Depends(get_db)):
    """
    获取集群状态
    """
    try:
        node_manager = NodeManager(db)
        cluster_status = await node_manager.get_cluster_status()
        return cluster_status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取集群状态失败: {str(e)}")
