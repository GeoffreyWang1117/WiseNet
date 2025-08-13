import asyncio
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import httpx
from sentence_transformers import SentenceTransformer
import numpy as np

from app.models.database import KnowledgeNode, QueryLog
from app.models.schemas import QueryRequest, SearchResult, FeedbackRequest
from app.core.config import settings
from app.services.reputation_manager import ReputationManager


class CollectiveRouter:
    """
    分布式协作路由器
    负责将查询路由到最合适的知识节点，并聚合结果
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.reputation_manager = ReputationManager(db)
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        
    async def route_query(
        self,
        query_id: str,
        query: str,
        domain: Optional[str] = None,
        max_results: int = 10,
        similarity_threshold: float = 0.7,
        include_nodes: Optional[List[str]] = None,
        exclude_nodes: Optional[List[str]] = None,
        require_expert: bool = False
    ) -> Dict[str, Any]:
        """
        路由查询到合适的知识节点
        """
        start_time = time.time()
        
        # 1. 选择目标节点
        target_nodes = await self._select_target_nodes(
            domain=domain,
            include_nodes=include_nodes,
            exclude_nodes=exclude_nodes,
            require_expert=require_expert
        )
        
        if not target_nodes:
            raise Exception("没有可用的知识节点")
        
        # 2. 生成查询嵌入
        query_embedding = self.embedding_model.encode([query])[0].tolist()
        
        # 3. 并行查询多个节点
        node_results = await self._query_nodes_parallel(
            target_nodes,
            query,
            query_embedding,
            max_results,
            similarity_threshold
        )
        
        # 4. 聚合和排序结果
        aggregated_results = await self._aggregate_results(
            node_results,
            max_results,
            query_embedding
        )
        
        response_time = int((time.time() - start_time) * 1000)
        
        return {
            "results": aggregated_results,
            "nodes_queried": len(target_nodes),
            "response_time_ms": response_time,
            "aggregation_method": "weighted_similarity_reputation"
        }
    
    async def _select_target_nodes(
        self,
        domain: Optional[str] = None,
        include_nodes: Optional[List[str]] = None,
        exclude_nodes: Optional[List[str]] = None,
        require_expert: bool = False
    ) -> List[Dict[str, Any]]:
        """
        选择目标知识节点
        """
        query = select(KnowledgeNode).where(
            KnowledgeNode.status == "active"
        )
        
        # 领域筛选
        if domain:
            query = query.where(
                KnowledgeNode.capabilities.op("@>")(f'{{"domains": ["{domain}"]}}"')
            )
        
        # 专家节点筛选
        if require_expert:
            query = query.where(
                KnowledgeNode.node_type == "expert"
            )
        
        # 包含特定节点
        if include_nodes:
            query = query.where(
                KnowledgeNode.id.in_(include_nodes)
            )
        
        # 排除特定节点
        if exclude_nodes:
            query = query.where(
                ~KnowledgeNode.id.in_(exclude_nodes)
            )
        
        # 按信誉分数排序
        query = query.order_by(KnowledgeNode.reputation_score.desc())
        
        result = await self.db.execute(query)
        nodes = result.scalars().all()
        
        return [
            {
                "id": node.id,
                "name": node.name,
                "endpoint_url": node.endpoint_url,
                "reputation_score": node.reputation_score,
                "node_type": node.node_type,
                "capabilities": node.capabilities or {}
            }
            for node in nodes
        ]
    
    async def _query_nodes_parallel(
        self,
        nodes: List[Dict[str, Any]],
        query: str,
        query_embedding: List[float],
        max_results: int,
        similarity_threshold: float
    ) -> List[Dict[str, Any]]:
        """
        并行查询多个知识节点
        """
        tasks = []
        
        for node in nodes:
            task = asyncio.create_task(
                self._query_single_node(
                    node,
                    query,
                    query_embedding,
                    max_results,
                    similarity_threshold
                )
            )
            tasks.append(task)
        
        # 等待所有查询完成，设置超时
        results = await asyncio.gather(
            *tasks,
            return_exceptions=True
        )
        
        # 过滤成功的结果
        successful_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"Node {nodes[i]['id']} query failed: {result}")
                continue
            successful_results.append(result)
        
        return successful_results
    
    async def _query_single_node(
        self,
        node: Dict[str, Any],
        query: str,
        query_embedding: List[float],
        max_results: int,
        similarity_threshold: float
    ) -> Dict[str, Any]:
        """
        查询单个知识节点
        """
        try:
            async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
                response = await client.post(
                    f"{node['endpoint_url']}/search",
                    json={
                        "query": query,
                        "query_embedding": query_embedding,
                        "max_results": max_results,
                        "similarity_threshold": similarity_threshold
                    }
                )
                response.raise_for_status()
                
                data = response.json()
                return {
                    "node_id": node["id"],
                    "node_name": node["name"],
                    "node_reputation": node["reputation_score"],
                    "results": data.get("results", []),
                    "response_time": data.get("response_time_ms", 0)
                }
                
        except Exception as e:
            # 记录节点查询失败，可能影响信誉分数
            await self._handle_node_error(node["id"], str(e))
            raise e
    
    async def _aggregate_results(
        self,
        node_results: List[Dict[str, Any]],
        max_results: int,
        query_embedding: List[float]
    ) -> List[SearchResult]:
        """
        聚合多个节点的搜索结果
        """
        all_results = []
        
        for node_result in node_results:
            for result in node_result["results"]:
                # 计算综合分数：相似度 × 节点信誉
                composite_score = (
                    result["similarity_score"] * 0.7 +
                    node_result["node_reputation"] * 0.3
                )
                
                search_result = SearchResult(
                    id=result["id"],
                    title=result["title"],
                    content=result["content"],
                    similarity_score=result["similarity_score"],
                    source_node_id=node_result["node_id"],
                    source_node_name=node_result["node_name"],
                    node_reputation=node_result["node_reputation"],
                    domain=result.get("domain"),
                    source_url=result.get("source_url"),
                    timestamp=result.get("timestamp", "2024-01-01T00:00:00"),
                    composite_score=composite_score
                )
                
                all_results.append(search_result)
        
        # 按综合分数排序并去重
        all_results = sorted(
            all_results,
            key=lambda x: x.composite_score,
            reverse=True
        )
        
        # 简单的去重逻辑（基于标题相似度）
        unique_results = self._deduplicate_results(all_results)
        
        return unique_results[:max_results]
    
    def _deduplicate_results(self, results: List[SearchResult]) -> List[SearchResult]:
        """
        结果去重
        """
        if not results:
            return []
        
        unique_results = [results[0]]
        
        for result in results[1:]:
            is_duplicate = False
            for unique_result in unique_results:
                # 简单的标题相似度检查
                similarity = self._calculate_text_similarity(
                    result.title,
                    unique_result.title
                )
                if similarity > 0.8:  # 相似度阈值
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_results.append(result)
        
        return unique_results
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """
        计算文本相似度
        """
        try:
            embeddings = self.embedding_model.encode([text1, text2])
            similarity = np.dot(embeddings[0], embeddings[1]) / (
                np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
            )
            return float(similarity)
        except:
            return 0.0
    
    async def process_feedback(self, feedback: FeedbackRequest) -> None:
        """
        处理用户反馈，更新节点信誉
        """
        # 根据反馈类型计算分数变化
        score_delta = {
            "helpful": 0.1,
            "not_helpful": -0.05,
            "irrelevant": -0.1,
            "spam": -0.2
        }.get(feedback.feedback_type, 0.0)
        
        # 如果有评分，也考虑进去
        if feedback.rating is not None:
            score_delta += (feedback.rating - 2.5) * 0.02  # 将1-5评分转换为-0.03到0.05的变化
        
        # 更新信誉分数
        await self.reputation_manager.adjust_reputation(
            feedback.result_id,  # 需要从结果ID找到对应的节点
            score_delta,
            f"User feedback: {feedback.feedback_type}"
        )
    
    async def log_query(
        self,
        query_id: str,
        query_request: QueryRequest,
        results: Dict[str, Any]
    ) -> None:
        """
        记录查询日志
        """
        query_embedding = self.embedding_model.encode([query_request.query])[0].tolist()
        
        log_entry = QueryLog(
            id=query_id,
            query_text=query_request.query,
            query_embedding=query_embedding,
            response_text=str(results.get("results", [])),
            latency_ms=results.get("response_time_ms", 0),
            timestamp=func.now()
        )
        
        self.db.add(log_entry)
        await self.db.commit()
    
    async def get_query_history(self, query_id: str) -> Optional[Dict[str, Any]]:
        """
        获取查询历史
        """
        query = select(QueryLog).where(QueryLog.id == query_id)
        result = await self.db.execute(query)
        log = result.scalar_one_or_none()
        
        if not log:
            return None
        
        return {
            "query_id": log.id,
            "query_text": log.query_text,
            "response_text": log.response_text,
            "latency_ms": log.latency_ms,
            "timestamp": log.timestamp,
            "user_feedback": log.user_feedback
        }
    
    async def get_popular_queries(self, limit: int, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取热门查询
        """
        query = select(
            QueryLog.query_text,
            func.count(QueryLog.id).label("query_count")
        ).group_by(QueryLog.query_text).order_by(
            func.count(QueryLog.id).desc()
        ).limit(limit)
        
        result = await self.db.execute(query)
        popular_queries = result.fetchall()
        
        return [
            {
                "query": row.query_text,
                "count": row.query_count
            }
            for row in popular_queries
        ]
    
    async def get_query_trends(self, days: int) -> Dict[str, Any]:
        """
        获取查询趋势
        """
        # 这里应该有更复杂的趋势分析逻辑
        query = select(
            func.date(QueryLog.timestamp).label("date"),
            func.count(QueryLog.id).label("count")
        ).where(
            QueryLog.timestamp >= func.now() - func.interval(f"{days} days")
        ).group_by(
            func.date(QueryLog.timestamp)
        ).order_by(
            func.date(QueryLog.timestamp)
        )
        
        result = await self.db.execute(query)
        trends = result.fetchall()
        
        return {
            "daily_counts": [
                {
                    "date": str(row.date),
                    "count": row.count
                }
                for row in trends
            ]
        }
    
    async def _handle_node_error(self, node_id: str, error: str) -> None:
        """
        处理节点错误，可能影响信誉分数
        """
        await self.reputation_manager.adjust_reputation(
            node_id,
            -0.02,
            f"Query error: {error}"
        )
