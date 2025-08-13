import httpx
import json
import base64
import io
import os
from typing import Dict, List, Optional, Any
import asyncio
from datetime import datetime


class OllamaClient:
    """Ollama 客户端集成"""

    def __init__(self, base_url: str = None):
        # 支持环境变量配置，避免硬编码
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.client = httpx.AsyncClient(timeout=60.0)

    async def list_models(self) -> List[Dict[str, Any]]:
        """获取可用的模型列表"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return data.get("models", [])
            return []
        except Exception as e:
            print(f"Error listing Ollama models: {e}")
            return []

    async def generate(
        self, model: str, prompt: str, stream: bool = False
    ) -> Dict[str, Any]:
        """生成文本回复"""
        payload = {"model": model, "prompt": prompt, "stream": stream}

        try:
            response = await self.client.post(
                f"{self.base_url}/api/generate", json=payload
            )
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    async def chat(self, model: str, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """聊天对话接口"""
        payload = {"model": model, "messages": messages, "stream": False}

        try:
            response = await self.client.post(f"{self.base_url}/api/chat", json=payload)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def generate_with_images(self, model: str, prompt: str, 
                                 images: List[str] = None) -> Dict[str, Any]:
        """支持图像输入的生成接口"""
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }
        
        if images:
            payload["images"] = images  # base64编码的图像
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json=payload
            )
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    async def close(self):
        """关闭客户端连接"""
        await self.client.aclose()


class OllamaKnowledgeNode:
    """基于 Ollama 的增强知识节点"""

    def __init__(
        self,
        node_id: str,
        name: str,
        domain: str,
        ollama_model: str,
        specialties: List[str],
    ):
        self.node_id = node_id
        self.name = name
        self.domain = domain
        self.ollama_model = ollama_model
        self.specialties = specialties
        self.reputation = 0.5
        self.query_count = 0
        self.success_count = 0

        # Ollama 客户端
        self.ollama_client = OllamaClient()

        # 知识库（用于 RAG）
        self.knowledge_base = []

    def add_context_knowledge(self, title: str, content: str, metadata: Dict = None):
        """添加上下文知识用于 RAG"""
        item = {
            "id": len(self.knowledge_base),
            "title": title,
            "content": content,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
        }
        self.knowledge_base.append(item)

    def get_relevant_context(self, query: str, top_k: int = 3) -> str:
        """简单的关键词匹配获取相关上下文"""
        query_words = query.lower().split()
        scored_items = []

        for item in self.knowledge_base:
            text = f"{item['title']} {item['content']}".lower()
            score = sum(1 for word in query_words if word in text)
            if score > 0:
                scored_items.append((score, item))

        # 按分数排序
        scored_items.sort(key=lambda x: x[0], reverse=True)

        # 构建上下文
        context_parts = []
        for _, item in scored_items[:top_k]:
            context_parts.append(f"标题: {item['title']}\n内容: {item['content']}")

        return "\n\n".join(context_parts)

    async def query(self, query_text: str, use_rag: bool = True) -> List[Dict]:
        """使用 Ollama 模型查询"""
        try:
            # 构建提示词
            if use_rag and self.knowledge_base:
                context = self.get_relevant_context(query_text)
                prompt = f"""你是一个{self.domain}领域的专家助手。请基于以下上下文信息回答用户的问题：

上下文信息：
{context}

用户问题：{query_text}

请提供准确、有用的回答："""
            else:
                prompt = f"""你是一个{self.domain}领域的专家助手，擅长{', '.join(self.specialties)}。

用户问题：{query_text}

请提供准确、有用的回答："""

            # 调用 Ollama
            response = await self.ollama_client.generate(
                model=self.ollama_model, prompt=prompt
            )

            if "error" in response:
                return [
                    {
                        "id": f"{self.node_id}_error",
                        "title": "Ollama 错误",
                        "content": f"模型调用失败: {response['error']}",
                        "similarity_score": 0.0,
                        "source_node_id": self.node_id,
                        "source_node_name": self.name,
                        "node_reputation": self.reputation,
                        "domain": self.domain,
                        "ollama_model": self.ollama_model,
                        "rank_in_node": 1,
                    }
                ]

            # 处理响应
            generated_text = response.get("response", "").strip()

            result = {
                "id": f"{self.node_id}_{int(datetime.now().timestamp())}",
                "title": f"Ollama ({self.ollama_model}) 回答",
                "content": generated_text,
                "similarity_score": 1.0,  # Ollama 生成的回答视为高相关性
                "source_node_id": self.node_id,
                "source_node_name": self.name,
                "node_reputation": self.reputation,
                "domain": self.domain,
                "ollama_model": self.ollama_model,
                "generation_time": response.get("total_duration", 0) / 1e9,  # 转换为秒
                "rank_in_node": 1,
            }

            self.query_count += 1
            return [result]

        except Exception as e:
            return [
                {
                    "id": f"{self.node_id}_exception",
                    "title": "节点异常",
                    "content": f"查询过程中发生错误: {str(e)}",
                    "similarity_score": 0.0,
                    "source_node_id": self.node_id,
                    "source_node_name": self.name,
                    "node_reputation": self.reputation,
                    "domain": self.domain,
                    "ollama_model": self.ollama_model,
                    "rank_in_node": 1,
                }
            ]

    def update_reputation(self, feedback_score: float):
        """更新节点信誉"""
        if feedback_score >= 0.7:
            self.success_count += 1

        # 计算新的信誉分数
        if self.query_count > 0:
            self.reputation = (self.reputation + feedback_score) / 2

        # 限制范围
        self.reputation = max(0.0, min(1.0, self.reputation))

    async def close(self):
        """关闭资源"""
        await self.ollama_client.close()

class MultimodalOllamaNode:
    """多模态 Ollama 节点 - 支持图像理解和生成"""
    
    def __init__(self, node_id: str, name: str, domain: str, 
                 ollama_model: str, specialties: List[str]):
        self.node_id = node_id
        self.name = name
        self.domain = domain
        self.ollama_model = ollama_model
        self.specialties = specialties
        self.reputation = 0.5
        self.query_count = 0
        self.success_count = 0
        
        # Ollama 客户端
        self.ollama_client = OllamaClient()
        
        # 多模态能力标识
        self.supports_vision = "llava" in ollama_model.lower()
        self.supports_generation = True
        
    async def analyze_image(self, image_base64: str, prompt: str = None) -> Dict[str, Any]:
        """分析图像内容"""
        if not self.supports_vision:
            return {"error": "此模型不支持视觉功能"}
            
        analysis_prompt = prompt or "请详细描述这张图片的内容，包括主要对象、场景、颜色、构图等元素。"
        
        try:
            response = await self.ollama_client.generate_with_images(
                model=self.ollama_model,
                prompt=analysis_prompt,
                images=[image_base64]
            )
            
            if "error" in response:
                return response
                
            return {
                "analysis": response.get('response', ''),
                "generation_time": response.get('total_duration', 0) / 1e9,
                "model": self.ollama_model
            }
            
        except Exception as e:
            return {"error": f"图像分析失败: {str(e)}"}
    
    async def generate_image_description(self, description: str) -> Dict[str, Any]:
        """根据描述生成图像创作提示"""
        prompt = f"""你是一个专业的图像创作助手。用户想要创作一张图像，描述如下：

{description}

请为这个描述生成详细的图像创作提示，包括：
1. 具体的视觉元素和构图
2. 颜色搭配建议
3. 风格和技法建议
4. 适合的创作工具或软件推荐

请用专业但易懂的语言回答。"""
        
        try:
            response = await self.ollama_client.generate(
                model=self.ollama_model,
                prompt=prompt
            )
            
            if "error" in response:
                return response
                
            return {
                "description": response.get('response', ''),
                "generation_time": response.get('total_duration', 0) / 1e9,
                "model": self.ollama_model
            }
            
        except Exception as e:
            return {"error": f"描述生成失败: {str(e)}"}
    
    async def query(self, query_text: str, image_data: str = None, 
                   query_type: str = "text") -> List[Dict]:
        """多模态查询接口"""
        try:
            result_content = ""
            generation_time = 0
            
            if query_type == "image_analysis" and image_data:
                # 图像分析
                analysis_result = await self.analyze_image(image_data, query_text)
                if "error" in analysis_result:
                    result_content = f"图像分析错误: {analysis_result['error']}"
                else:
                    result_content = analysis_result['analysis']
                    generation_time = analysis_result.get('generation_time', 0)
                    
            elif query_type == "image_generation":
                # 图像创作提示生成
                gen_result = await self.generate_image_description(query_text)
                if "error" in gen_result:
                    result_content = f"创作提示生成错误: {gen_result['error']}"
                else:
                    result_content = gen_result['description']
                    generation_time = gen_result.get('generation_time', 0)
                    
            else:
                # 普通文本查询
                if self.supports_vision and "图" in query_text:
                    # 针对图像相关查询优化提示词
                    enhanced_prompt = f"""你是一个视觉AI专家，擅长图像理解和创作指导。用户询问：

{query_text}

请基于你的视觉AI知识提供专业的回答。如果涉及图像创作，请提供具体的创作建议。"""
                else:
                    enhanced_prompt = f"""你是一个{self.domain}领域的专家助手，擅长{', '.join(self.specialties)}。

用户问题：{query_text}

请提供准确、有用的回答："""
                
                response = await self.ollama_client.generate(
                    model=self.ollama_model,
                    prompt=enhanced_prompt
                )
                
                if "error" in response:
                    result_content = f"查询失败: {response['error']}"
                else:
                    result_content = response.get('response', '')
                    generation_time = response.get('total_duration', 0) / 1e9
            
            # 构建返回结果
            result = {
                'id': f"{self.node_id}_{int(datetime.now().timestamp())}",
                'title': f"{self.name} - {query_type.replace('_', ' ').title()}",
                'content': result_content,
                'similarity_score': 1.0,
                'source_node_id': self.node_id,
                'source_node_name': self.name,
                'node_reputation': self.reputation,
                'domain': self.domain,
                'ollama_model': self.ollama_model,
                'generation_time': generation_time,
                'query_type': query_type,
                'supports_vision': self.supports_vision,
                'rank_in_node': 1
            }
            
            self.query_count += 1
            return [result]
            
        except Exception as e:
            return [{
                'id': f"{self.node_id}_exception",
                'title': "多模态查询异常",
                'content': f"查询过程中发生错误: {str(e)}",
                'similarity_score': 0.0,
                'source_node_id': self.node_id,
                'source_node_name': self.name,
                'node_reputation': self.reputation,
                'domain': self.domain,
                'ollama_model': self.ollama_model,
                'query_type': query_type,
                'rank_in_node': 1
            }]
    
    def update_reputation(self, feedback_score: float):
        """更新节点信誉"""
        if feedback_score >= 0.7:
            self.success_count += 1
        
        if self.query_count > 0:
            self.reputation = (self.reputation + feedback_score) / 2
        
        self.reputation = max(0.0, min(1.0, self.reputation))
    
    async def close(self):
        """关闭资源"""
        await self.ollama_client.close()

class EnhancedCollectiveRouter:
    """增强的集体路由器，支持 Ollama 节点"""

    def __init__(self):
        self.nodes = {}
        self.ollama_client = OllamaClient()

    def add_node(self, node):
        """添加节点（支持普通节点和 Ollama 节点）"""
        self.nodes[node.node_id] = node

    async def get_available_models(self) -> List[str]:
        """获取可用的 Ollama 模型"""
        models = await self.ollama_client.list_models()
        return [model.get("name", "") for model in models if model.get("name")]

    async def route_query(
        self, query: str, max_nodes: int = 3, prefer_ollama: bool = False, min_similarity: float = 0.3
    ) -> List[Dict]:
        """路由查询到最适合的节点"""
        if not self.nodes:
            return []

        # 根据偏好排序节点
        sorted_nodes = list(self.nodes.values())
        if prefer_ollama:
            # 优先选择 Ollama 节点
            sorted_nodes.sort(
                key=lambda n: (
                    isinstance(n, OllamaKnowledgeNode),  # Ollama 节点优先
                    n.reputation,  # 然后按信誉排序
                ),
                reverse=True,
            )
        else:
            # 按信誉排序
            sorted_nodes.sort(key=lambda n: n.reputation, reverse=True)

        # 选择前几个节点
        selected_nodes = sorted_nodes[:max_nodes]

        # 并行查询
        tasks = []
        for node in selected_nodes:
            if isinstance(node, OllamaKnowledgeNode):
                tasks.append(node.query(query, use_rag=True))
            else:
                tasks.append(node.query(query))

        # 等待所有查询完成
        results_lists = await asyncio.gather(*tasks, return_exceptions=True)

        # 合并结果并过滤低相关性结果
        all_results = []
        for results in results_lists:
            if isinstance(results, list):
                for result in results:
                    # 对于Ollama节点，相似度始终为1.0，我们保留
                    # 对于知识库节点，只保留相似度超过阈值的结果
                    if (result.get('ollama_model') or 
                        result.get('similarity_score', 0) >= min_similarity):
                        all_results.append(result)

        # 按相关性和节点信誉排序
        all_results.sort(
            key=lambda r: (r["similarity_score"] * r["node_reputation"]), reverse=True
        )

        # 进一步限制结果数量，避免过多不相关结果
        max_results = 10 if prefer_ollama else 8
        return all_results[:max_results]

    async def close(self):
        """关闭所有资源"""
        await self.ollama_client.close()
        for node in self.nodes.values():
            if hasattr(node, "close"):
                await node.close()

    def submit_feedback(
        self, result_id: str, feedback_score: float, comment: str = None
    ) -> bool:
        """提交反馈"""
        try:
            # 结果ID格式: "ollama_llama3_latest_1755106738" 或 "node_general_0"
            # 需要提取节点ID部分（去掉最后的时间戳或序号）
            
            # 分割result_id
            parts = result_id.split("_")
            
            if len(parts) >= 3:
                # 对于Ollama节点: ollama_llama3_latest_timestamp -> ollama_llama3_latest
                # 对于普通节点: node_general_0 -> node_general
                if parts[0] == "ollama":
                    # Ollama节点格式: ollama_模型名_版本_时间戳
                    node_id = "_".join(parts[:-1])  # 去掉最后的时间戳
                else:
                    # 普通节点格式: node_域名_序号
                    node_id = "_".join(parts[:-1])  # 去掉最后的序号
            else:
                return False
            
            print(f"反馈处理: result_id={result_id} -> node_id={node_id}")
            
            # 查找对应的节点
            if node_id in self.nodes:
                node = self.nodes[node_id]
                node.update_reputation(feedback_score)
                print(f"节点 {node.name} 信誉更新: {node.reputation:.3f}")
                return True
            else:
                print(f"未找到节点: {node_id}，可用节点: {list(self.nodes.keys())}")
                return False
                
        except Exception as e:
            print(f"反馈处理异常: {e}")
            return False

    def get_cluster_status(self) -> Dict[str, Any]:
        """获取集群状态"""
        total_queries = sum(node.query_count for node in self.nodes.values())
        total_knowledge = 0
        reputation_sum = 0

        for node in self.nodes.values():
            if hasattr(node, "knowledge_items"):
                total_knowledge += len(node.knowledge_items)
            elif hasattr(node, "knowledge_base"):
                total_knowledge += len(node.knowledge_base)
            reputation_sum += node.reputation

        avg_reputation = reputation_sum / len(self.nodes) if self.nodes else 0

        # 统计不同类型的节点
        ollama_nodes = sum(
            1 for node in self.nodes.values() if isinstance(node, OllamaKnowledgeNode)
        )
        knowledge_nodes = len(self.nodes) - ollama_nodes

        return {
            "total_nodes": len(self.nodes),
            "ollama_nodes": ollama_nodes,
            "knowledge_nodes": knowledge_nodes,
            "total_queries": total_queries,
            "total_knowledge_items": total_knowledge,
            "average_reputation": round(avg_reputation, 3),
            "active": len(self.nodes) > 0,
        }
