import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import asyncio
import random
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

# 导入外部API相关模块
try:
    from .api_key_manager import APIKeyManager
    from .external_api import ExternalAPIClient, APIProvider
except ImportError:
    # 如果加密库未安装，提供备用实现
    APIKeyManager = None
    ExternalAPIClient = None
    APIProvider = None


class MockKnowledgeNode:
    """模拟知识节点 - 在单机上模拟分布式节点"""

    def __init__(self, node_id: str, name: str, domain: str, specialties: List[str]):
        self.node_id = node_id
        self.name = name
        self.domain = domain
        self.specialties = specialties
        self.reputation = 0.5  # 初始信誉分数
        self.query_count = 0
        self.success_count = 0

        # 知识库存储
        self.knowledge_items = []
        self.embeddings = None
        self.faiss_index = None

        # 嵌入模型（实际部署时可以考虑模型共享以节省内存）
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    def add_knowledge_item(self, title: str, content: str, metadata: Dict = None):
        """添加知识条目"""
        item = {
            "id": len(self.knowledge_items),
            "title": title,
            "content": content,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
        }
        self.knowledge_items.append(item)

    def build_index(self):
        """构建向量索引"""
        if not self.knowledge_items:
            return

        # 准备文本数据
        texts = [f"{item['title']} {item['content']}" for item in self.knowledge_items]

        # 生成嵌入向量
        print(f"Building embeddings for node {self.name}...")
        self.embeddings = self.embedding_model.encode(texts)

        # 构建FAISS索引
        dimension = self.embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatIP(dimension)  # 内积相似度

        # 归一化向量（用于余弦相似度）
        faiss.normalize_L2(self.embeddings)
        self.faiss_index.add(self.embeddings.astype("float32"))

        print(f"Node {self.name} index built with {len(self.knowledge_items)} items")

    async def query(self, query_text: str, top_k: int = 5) -> List[Dict]:
        """查询知识节点"""
        if not self.faiss_index:
            return []

        # 模拟网络延迟
        delay = random.uniform(0.1, 0.8)  # 不同节点有不同的"网络延迟"
        await asyncio.sleep(delay)

        # 生成查询向量
        query_embedding = self.embedding_model.encode([query_text])
        faiss.normalize_L2(query_embedding)

        # 搜索
        scores, indices = self.faiss_index.search(
            query_embedding.astype("float32"), top_k
        )

        results = []
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(self.knowledge_items):
                item = self.knowledge_items[idx]
                results.append(
                    {
                        "id": f"{self.node_id}_{item['id']}",
                        "title": item["title"],
                        "content": item["content"],
                        "similarity_score": float(score),
                        "source_node_id": self.node_id,
                        "source_node_name": self.name,
                        "node_reputation": self.reputation,
                        "domain": self.domain,
                        "rank_in_node": i + 1,
                    }
                )

        self.query_count += 1
        return results

    def update_reputation(self, feedback_score: float):
        """更新节点信誉"""
        # 简单的指数加权移动平均
        self.reputation = self.reputation * 0.9 + feedback_score * 0.1
        self.reputation = max(0.1, min(1.0, self.reputation))  # 限制在[0.1, 1.0]范围内

    def get_stats(self) -> Dict:
        """获取节点统计信息"""
        success_rate = (
            self.success_count / self.query_count if self.query_count > 0 else 0
        )
        return {
            "node_id": self.node_id,
            "name": self.name,
            "domain": self.domain,
            "reputation": self.reputation,
            "query_count": self.query_count,
            "success_count": self.success_count,
            "success_rate": success_rate,
            "knowledge_items_count": len(self.knowledge_items),
        }


class SimpleCollectiveRouter:
    """简化的集体路由器"""

    def __init__(self):
        self.nodes: Dict[str, MockKnowledgeNode] = {}
        self.query_history = []

    def add_node(self, node: MockKnowledgeNode):
        """添加知识节点"""
        self.nodes[node.node_id] = node

    def _select_nodes_for_query(
        self,
        query: str,
        max_nodes: int = 3,
        prefer_ollama: bool = False,
        prefer_external_api: bool = False,
    ) -> List[MockKnowledgeNode]:
        """基于查询内容选择最合适的节点"""
        # 简单的关键词匹配选择策略
        query_lower = query.lower()

        node_scores = []
        for node in self.nodes.values():
            score = node.reputation  # 基础分数是信誉度

            # 领域匹配加分
            if any(specialty.lower() in query_lower for specialty in node.specialties):
                score += 0.3

            # 领域关键词匹配
            domain_keywords = {
                "general": ["什么", "如何", "为什么", "介绍", "解释"],
                "tech": [
                    "编程",
                    "代码",
                    "算法",
                    "系统",
                    "架构",
                    "python",
                    "java",
                    "ai",
                    "机器学习",
                ],
                "academic": ["研究", "论文", "理论", "学术", "科学"],
                "business": ["商业", "市场", "营销", "管理", "商务"],
                "design": ["设计", "用户体验", "ui", "ux", "界面", "产品"],
            }

            if node.domain in domain_keywords:
                if any(
                    keyword in query_lower for keyword in domain_keywords[node.domain]
                ):
                    score += 0.2

            node_scores.append((score, node))

        # 按分数排序，选择前N个节点
        node_scores.sort(key=lambda x: x[0], reverse=True)

        # 根据偏好选择节点
        if prefer_external_api:
            # 优先选择外部API节点
            external_nodes = [
                node
                for score, node in node_scores
                if hasattr(node, "node_id") and node.node_id.startswith("external_")
            ]
            other_nodes = [
                node
                for score, node in node_scores
                if not (
                    hasattr(node, "node_id") and node.node_id.startswith("external_")
                )
            ]
            all_selected = (external_nodes + other_nodes)[:max_nodes]
            selected_nodes = all_selected
        elif prefer_ollama:
            # 优先选择Ollama节点
            ollama_nodes = [
                node for score, node in node_scores if hasattr(node, "ollama_model")
            ]
            other_nodes = [
                node for score, node in node_scores if not hasattr(node, "ollama_model")
            ]
            # 优先返回Ollama节点，然后是其他节点
            all_selected = (ollama_nodes + other_nodes)[:max_nodes]
            selected_nodes = all_selected
        else:
            selected_nodes = [node for score, node in node_scores[:max_nodes]]

        return selected_nodes

    async def route_query(
        self,
        query: str,
        max_results: int = 10,
        max_nodes: int = None,
        prefer_ollama: bool = False,
        prefer_external_api: bool = False,
        min_similarity: float = 0.2,
    ) -> Dict[str, Any]:
        """路由查询到合适节点并聚合结果"""
        start_time = asyncio.get_event_loop().time()

        # 使用max_nodes参数（如果提供）
        if max_nodes is not None:
            max_results = max_nodes

        # 1. 选择节点
        selected_nodes = self._select_nodes_for_query(
            query,
            max_nodes=max_results,
            prefer_ollama=prefer_ollama,
            prefer_external_api=prefer_external_api,
        )

        if not selected_nodes:
            return {
                "query": query,
                "results": [],
                "nodes_queried": 0,
                "response_time_ms": 0,
                "message": "No suitable nodes found",
            }

        # 2. 并行查询多个节点
        tasks = []
        for node in selected_nodes:
            # 根据节点类型调用不同的查询方法
            if hasattr(node, "ollama_model"):  # Ollama节点
                task = asyncio.create_task(node.query(query))
            else:  # MockKnowledgeNode
                task = asyncio.create_task(node.query(query, top_k=5))
            tasks.append(task)

        node_results = await asyncio.gather(*tasks, return_exceptions=True)

        # 3. 聚合结果
        all_results = []
        successful_nodes = 0

        for i, results in enumerate(node_results):
            if isinstance(results, Exception):
                print(f"Node {selected_nodes[i].name} query failed: {results}")
                continue

            successful_nodes += 1
            selected_nodes[i].success_count += 1

            for result in results:
                # 计算综合分数：相似度 * 0.7 + 节点信誉 * 0.3
                composite_score = (
                    result["similarity_score"] * 0.7 + result["node_reputation"] * 0.3
                )
                result["composite_score"] = composite_score
                all_results.append(result)

        # 4. 排序和去重
        all_results.sort(key=lambda x: x["composite_score"], reverse=True)
        unique_results = self._deduplicate_results(all_results)
        final_results = unique_results[:max_results]

        # 5. 记录查询历史
        end_time = asyncio.get_event_loop().time()
        response_time = int((end_time - start_time) * 1000)

        query_record = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "nodes_queried": successful_nodes,
            "total_results": len(final_results),
            "response_time_ms": response_time,
        }
        self.query_history.append(query_record)

        return {
            "query": query,
            "results": final_results,
            "nodes_queried": successful_nodes,
            "response_time_ms": response_time,
            "selected_node_names": [node.name for node in selected_nodes],
        }

    def _deduplicate_results(self, results: List[Dict]) -> List[Dict]:
        """简单的结果去重"""
        seen_titles = set()
        unique_results = []

        for result in results:
            title = result["title"].lower().strip()
            if title not in seen_titles:
                seen_titles.add(title)
                unique_results.append(result)

        return unique_results

    def submit_feedback(self, result_id: str, feedback_score: float):
        """提交用户反馈，更新节点信誉"""
        # 从result_id解析出节点ID
        if "_" in result_id:
            node_id = result_id.split("_")[0]
            if node_id in self.nodes:
                self.nodes[node_id].update_reputation(feedback_score)
                return True
        return False

    def get_cluster_status(self) -> Dict:
        """获取集群状态"""
        total_queries = sum(node.query_count for node in self.nodes.values())
        total_knowledge = sum(len(node.knowledge_items) for node in self.nodes.values())
        avg_reputation = (
            np.mean([node.reputation for node in self.nodes.values()])
            if self.nodes
            else 0
        )

        return {
            "total_nodes": len(self.nodes),
            "total_queries": total_queries,
            "total_knowledge_items": total_knowledge,
            "average_reputation": float(avg_reputation),
            "recent_queries": len(
                [q for q in self.query_history if q["timestamp"] > "2024-01-01"]
            ),
            "node_stats": [node.get_stats() for node in self.nodes.values()],
        }


class ExternalAPINode(MockKnowledgeNode):
    """外部API节点 - 集成第三方大模型服务"""

    def __init__(self, node_id: str, name: str, provider: str, model: str, api_client):
        self.node_id = node_id
        self.name = name
        self.domain = f"External API - {provider}"
        self.provider = provider
        self.model = model
        self.api_client = api_client
        self.specialties = [f"{provider} {model}", "AI对话", "文本生成", "问答"]
        self.reputation = 0.8  # 外部API通常有较高的初始信誉
        self.query_count = 0
        self.success_count = 0

    def add_knowledge_item(self, title: str, content: str, metadata: Dict = None):
        """外部API节点不需要本地知识库"""
        pass

    def build_index(self):
        """外部API节点不需要构建本地索引"""
        pass

    async def query(self, query_text: str, top_k: int = 1) -> List[Dict]:
        """查询外部API"""
        try:
            response = await self.api_client.query_external_api(
                provider=self.provider, model=self.model, query=query_text
            )

            self.query_count += 1

            if response.success:
                self.success_count += 1
                return [
                    {
                        "id": f"{self.node_id}_api_response",
                        "title": f"{self.provider} {self.model} 回复",
                        "content": response.content,
                        "similarity_score": 0.95,  # 外部API假设高相关性
                        "source_node_id": self.node_id,
                        "source_node_name": self.name,
                        "node_reputation": self.reputation,
                        "domain": self.domain,
                        "rank_in_node": 1,
                        "provider": self.provider,
                        "model": self.model,
                        "usage": response.usage,
                    }
                ]
            else:
                return [
                    {
                        "id": f"{self.node_id}_api_error",
                        "title": f"{self.provider} API 错误",
                        "content": f"API调用失败: {response.error}",
                        "similarity_score": 0.1,
                        "source_node_id": self.node_id,
                        "source_node_name": self.name,
                        "node_reputation": 0.1,
                        "domain": self.domain,
                        "rank_in_node": 1,
                        "provider": self.provider,
                        "model": self.model,
                        "is_error": True,
                    }
                ]

        except Exception as e:
            return [
                {
                    "id": f"{self.node_id}_exception",
                    "title": f"{self.provider} 连接异常",
                    "content": f"无法连接到{self.provider}: {str(e)}",
                    "similarity_score": 0.1,
                    "source_node_id": self.node_id,
                    "source_node_name": self.name,
                    "node_reputation": 0.1,
                    "domain": self.domain,
                    "rank_in_node": 1,
                    "is_error": True,
                }
            ]

    def update_reputation(self, feedback_score: float):
        """更新外部API节点信誉"""
        # 外部API节点的信誉更新更保守
        learning_rate = 0.05
        self.reputation = (
            self.reputation * (1 - learning_rate) + feedback_score * learning_rate
        )
        self.reputation = max(0.1, min(1.0, self.reputation))

    def get_stats(self) -> Dict:
        """获取外部API节点统计信息"""
        success_rate = (
            self.success_count / self.query_count if self.query_count > 0 else 0
        )
        return {
            "node_id": self.node_id,
            "name": self.name,
            "domain": self.domain,
            "reputation": self.reputation,
            "query_count": self.query_count,
            "success_count": self.success_count,
            "success_rate": success_rate,
            "knowledge_items_count": 0,  # 外部API节点不维护本地知识库
            "type": "external_api",  # 明确标记为外部API类型
            "provider": self.provider,
            "model": self.model,
        }


class EnhancedSimpleCluster(SimpleCollectiveRouter):
    """
    增强的集群管理器，集成外部API支持和密钥管理
    """

    def __init__(self):
        super().__init__()
        try:
            # 尝试导入和初始化API密钥管理器
            from app.core.api_key_manager import APIKeyManager
            from app.core.external_api import ExternalAPIClient

            self.api_key_manager = APIKeyManager()
            self.external_api_client = ExternalAPIClient(self.api_key_manager)
            self.enhanced_features_available = True

            print("✅ API密钥管理器初始化成功")

        except ImportError as e:
            print(f"⚠️ 外部API功能不可用: {e}")
            self.api_key_manager = None
            self.external_api_client = None
            self.enhanced_features_available = False

    def add_external_api_node(self, provider: str, model: str, node_name: str = None):
        """添加外部API节点"""
        if not self.enhanced_features_available:
            return False

        node_name = node_name or f"{provider.title()} API 节点"
        node_id = f"external_{provider}_{model}".replace(".", "_").replace("-", "_")

        try:
            api_node = ExternalAPINode(
                node_id=node_id,
                name=node_name,
                provider=provider,
                model=model,
                api_client=self.external_api_client,
            )

            self.add_node(api_node)
            return True

        except Exception as e:
            print(f"❌ 添加外部API节点失败 {provider}/{model}: {e}")
            return False

    def get_available_providers(self):
        """获取支持的API提供商列表"""
        if not self.enhanced_features_available:
            return []

        return [
            {
                "name": "openai",
                "display_name": "OpenAI",
                "models": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
            },
            {
                "name": "anthropic",
                "display_name": "Anthropic",
                "models": ["claude-3-haiku", "claude-3-sonnet", "claude-3-opus"],
            },
            {
                "name": "google",
                "display_name": "Google Gemini",
                "models": ["gemini-pro", "gemini-pro-vision"],
            },
            {
                "name": "deepseek",
                "display_name": "DeepSeek",
                "models": ["deepseek-chat", "deepseek-coder"],
            },
            {
                "name": "zhipuai",
                "display_name": "ZhipuAI",
                "models": ["glm-4", "glm-3-turbo"],
            },
        ]

    async def initialize_from_saved_keys(self):
        """从保存的密钥初始化外部API节点"""
        if not self.enhanced_features_available:
            return

        try:
            saved_keys = self.api_key_manager.get_all_saved_keys()
            for provider in saved_keys:
                # 为每个provider的默认模型创建节点
                provider_info = next(
                    (
                        p
                        for p in self.get_available_providers()
                        if p["name"] == provider
                    ),
                    None,
                )

                if provider_info and provider_info["models"]:
                    default_model = provider_info["models"][0]
                    success = self.add_external_api_node(
                        provider, default_model, f"{provider_info['display_name']} 助手"
                    )

                    if success:
                        print(
                            f"✅ 已添加外部API节点: {provider_info['display_name']} ({default_model})"
                        )

        except Exception as e:
            print(f"⚠️ 初始化外部API节点时出错: {e}")
