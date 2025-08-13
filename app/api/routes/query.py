from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import List
from uuid import uuid4

from app.models.schemas import QueryRequest, QueryResponse, FeedbackRequest
from app.services.collective_router import CollectiveRouter
from app.core.database import get_db

router = APIRouter()


@router.post("/search", response_model=QueryResponse)
async def search_knowledge(
    query_request: QueryRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    在分布式知识网络中搜索答案
    
    - **query**: 查询文本
    - **domain**: 可选的领域筛选
    - **max_results**: 最大结果数量
    - **similarity_threshold**: 相似度阈值
    """
    try:
        # 初始化集体路由器
        router_service = CollectiveRouter(db)
        
        # 生成查询ID
        query_id = str(uuid4())
        
        # 执行分布式查询
        results = await router_service.route_query(
            query_id=query_id,
            query=query_request.query,
            domain=query_request.domain,
            max_results=query_request.max_results,
            similarity_threshold=query_request.similarity_threshold,
            include_nodes=query_request.include_nodes,
            exclude_nodes=query_request.exclude_nodes,
            require_expert=query_request.require_expert
        )
        
        # 记录查询日志（后台任务）
        background_tasks.add_task(
            router_service.log_query,
            query_id,
            query_request,
            results
        )
        
        return QueryResponse(
            query_id=query_id,
            results=results["results"],
            total_nodes_queried=results["nodes_queried"],
            response_time_ms=results["response_time_ms"],
            aggregation_method=results["aggregation_method"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.post("/feedback")
async def submit_feedback(
    feedback: FeedbackRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    提交查询结果反馈
    
    - **query_id**: 查询ID
    - **result_id**: 结果ID
    - **feedback_type**: 反馈类型 (helpful/not_helpful/irrelevant/spam)
    - **rating**: 评分 (0-5)
    - **comment**: 评论
    """
    try:
        router_service = CollectiveRouter(db)
        
        # 处理反馈并更新信誉分数
        await router_service.process_feedback(feedback)
        
        return {"message": "反馈已提交", "status": "success"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"反馈提交失败: {str(e)}")


@router.get("/history/{query_id}")
async def get_query_history(
    query_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    获取查询历史
    
    - **query_id**: 查询ID
    """
    try:
        router_service = CollectiveRouter(db)
        history = await router_service.get_query_history(query_id)
        
        if not history:
            raise HTTPException(status_code=404, detail="查询历史不存在")
            
        return history
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史失败: {str(e)}")


@router.get("/analytics/popular")
async def get_popular_queries(
    limit: int = 10,
    domain: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    获取热门查询分析
    
    - **limit**: 返回数量限制
    - **domain**: 可选的领域筛选
    """
    try:
        router_service = CollectiveRouter(db)
        popular_queries = await router_service.get_popular_queries(limit, domain)
        
        return {
            "popular_queries": popular_queries,
            "total": len(popular_queries)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取热门查询失败: {str(e)}")


@router.get("/analytics/trends")
async def get_query_trends(
    days: int = 7,
    db: AsyncSession = Depends(get_db)
):
    """
    获取查询趋势分析
    
    - **days**: 分析天数
    """
    try:
        router_service = CollectiveRouter(db)
        trends = await router_service.get_query_trends(days)
        
        return {
            "trends": trends,
            "period_days": days
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取查询趋势失败: {str(e)}")
