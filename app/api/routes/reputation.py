from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import ReputationUpdate
from app.services.reputation_manager import ReputationManager
from app.core.database import get_db

router = APIRouter()


@router.get("/nodes/{node_id}")
async def get_node_reputation(
    node_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    获取节点信誉分数
    
    - **node_id**: 节点ID
    """
    try:
        reputation_manager = ReputationManager(db)
        reputation = await reputation_manager.get_node_reputation(node_id)
        
        if reputation is None:
            raise HTTPException(status_code=404, detail="节点不存在")
            
        return {
            "node_id": node_id,
            "reputation_score": reputation["score"],
            "ranking": reputation["ranking"],
            "total_nodes": reputation["total_nodes"],
            "last_updated": reputation["last_updated"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取信誉分数失败: {str(e)}")


@router.get("/nodes/{node_id}/history")
async def get_reputation_history(
    node_id: str,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """
    获取节点信誉变更历史
    
    - **node_id**: 节点ID
    - **limit**: 返回记录数量限制
    """
    try:
        reputation_manager = ReputationManager(db)
        history = await reputation_manager.get_reputation_history(node_id, limit)
        
        return {
            "node_id": node_id,
            "history": history,
            "total": len(history)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取信誉历史失败: {str(e)}")


@router.get("/leaderboard")
async def get_reputation_leaderboard(
    limit: int = 20,
    node_type: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    获取信誉排行榜
    
    - **limit**: 返回数量限制
    - **node_type**: 过滤节点类型
    """
    try:
        reputation_manager = ReputationManager(db)
        leaderboard = await reputation_manager.get_leaderboard(limit, node_type)
        
        return {
            "leaderboard": leaderboard,
            "total": len(leaderboard),
            "node_type": node_type
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取排行榜失败: {str(e)}")


@router.post("/update")
async def update_reputation(
    update: ReputationUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    更新节点信誉分数（内部API）
    
    - **update**: 信誉更新信息
    """
    try:
        reputation_manager = ReputationManager(db)
        
        success = await reputation_manager.update_reputation(
            node_id=update.node_id,
            new_score=update.new_score,
            reason=update.reason,
            details=update.details
        )
        
        if not success:
            raise HTTPException(status_code=404, detail="节点不存在")
            
        return {
            "message": "信誉分数更新成功",
            "node_id": update.node_id,
            "new_score": update.new_score
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"信誉更新失败: {str(e)}")


@router.get("/analytics/distribution")
async def get_reputation_distribution(db: AsyncSession = Depends(get_db)):
    """
    获取信誉分数分布统计
    """
    try:
        reputation_manager = ReputationManager(db)
        distribution = await reputation_manager.get_reputation_distribution()
        
        return {
            "distribution": distribution,
            "statistics": {
                "total_nodes": distribution.get("total_nodes", 0),
                "average_score": distribution.get("average_score", 0.0),
                "median_score": distribution.get("median_score", 0.0),
                "std_deviation": distribution.get("std_deviation", 0.0)
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分布统计失败: {str(e)}")


@router.get("/analytics/trends")
async def get_reputation_trends(
    days: int = 30,
    db: AsyncSession = Depends(get_db)
):
    """
    获取信誉变化趋势分析
    
    - **days**: 分析天数
    """
    try:
        reputation_manager = ReputationManager(db)
        trends = await reputation_manager.get_reputation_trends(days)
        
        return {
            "trends": trends,
            "period_days": days,
            "summary": trends.get("summary", {})
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取趋势分析失败: {str(e)}")


@router.post("/recalculate")
async def recalculate_all_reputations(db: AsyncSession = Depends(get_db)):
    """
    重新计算所有节点的信誉分数（管理员功能）
    """
    try:
        reputation_manager = ReputationManager(db)
        result = await reputation_manager.recalculate_all_reputations()
        
        return {
            "message": "信誉分数重新计算完成",
            "nodes_updated": result["nodes_updated"],
            "average_change": result["average_change"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重新计算失败: {str(e)}")
