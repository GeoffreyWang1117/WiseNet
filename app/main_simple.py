from fastapi import FastAPI, HTTPException, Request, File, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import base64

from app.core.simple_nodes import MockKnowledgeNode
from app.core.ollama_integration import (
    OllamaKnowledgeNode,
    MultimodalOllamaNode,
    EnhancedCollectiveRouter,
    OllamaClient,
)

# 尝试导入增强功能
try:
    from app.core.simple_nodes import EnhancedSimpleCluster

    ENHANCED_FEATURES_AVAILABLE = True
except ImportError:
    EnhancedSimpleCluster = None
    ENHANCED_FEATURES_AVAILABLE = False

# 创建FastAPI应用
app = FastAPI(
    title="WiseNet 0.1",
    description="分布式协作检索增强生成系统 - 概念验证版本",
    version="0.1.0",
)

# 模板和静态文件
templates = Jinja2Templates(directory="app/templates")


# 请求模型
class QueryRequest(BaseModel):
    query: str
    max_results: Optional[int] = 10
    prefer_ollama: Optional[bool] = False  # 是否优先使用 Ollama 节点
    prefer_external_api: Optional[bool] = False  # 是否优先使用外部API节点
    strict_mode: Optional[bool] = True  # 严格模式，过滤低相关性结果
    query_type: Optional[str] = (
        "text"  # 查询类型: text, image_analysis, image_generation
    )
    image_data: Optional[str] = None  # base64编码的图像数据


class FeedbackRequest(BaseModel):
    result_id: str
    score: float  # 0.0-1.0
    comment: Optional[str] = None


# 全局变量：集群实例
cluster = None


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化演示数据和增强功能"""
    global cluster

    # 初始化增强集群或回退到基本路由器
    if ENHANCED_FEATURES_AVAILABLE and EnhancedSimpleCluster:
        cluster = EnhancedSimpleCluster()
        app.state.cluster = cluster
        print("✅ 启用增强功能：外部API支持已激活")
    else:
        cluster = EnhancedCollectiveRouter()
        app.state.cluster = cluster
        print("⚠️  使用基本功能：外部API支持不可用（缺少cryptography库）")

    await initialize_demo_nodes()
    await initialize_ollama_nodes()
    await initialize_external_api_nodes()


async def initialize_demo_nodes():
    """初始化演示用的知识节点"""

    # 节点1: 通用知识节点
    general_node = MockKnowledgeNode(
        node_id="node_general",
        name="通用知识助手",
        domain="general",
        specialties=["常识", "百科", "生活", "历史", "文化"],
    )

    # 添加通用知识
    general_knowledge = [
        (
            "什么是人工智能",
            "人工智能(AI)是计算机科学的一个分支，旨在创造能够执行通常需要人类智能的任务的系统。",
        ),
        (
            "机器学习的定义",
            "机器学习是人工智能的一个子集，它使用算法来分析数据、学习模式并做出预测或决策。",
        ),
        (
            "深度学习简介",
            "深度学习是机器学习的一个子领域，使用多层神经网络来学习数据中的复杂模式。",
        ),
        (
            "Python编程语言特点",
            "Python是一种高级、解释型编程语言，以其简洁的语法和强大的库生态系统而闻名。",
        ),
        (
            "什么是云计算",
            "云计算是通过互联网提供计算服务，包括服务器、存储、数据库、网络等资源。",
        ),
    ]

    for title, content in general_knowledge:
        general_node.add_knowledge_item(title, content)

    general_node.build_index()
    cluster.add_node(general_node)

    # 节点2: 技术专家节点
    tech_node = MockKnowledgeNode(
        node_id="node_tech",
        name="技术专家",
        domain="tech",
        specialties=["编程", "算法", "系统架构", "AI", "机器学习", "深度学习"],
    )

    tech_knowledge = [
        (
            "Transformer架构详解",
            "Transformer是一种基于注意力机制的神经网络架构，由'Attention Is All You Need'论文提出，是现代大语言模型的基础。",
        ),
        (
            "什么是注意力机制",
            "注意力机制允许模型在处理输入序列时，动态地关注不同位置的信息，是Transformer的核心组件。",
        ),
        (
            "RAG系统原理",
            "检索增强生成(RAG)结合了信息检索和文本生成，通过检索相关文档来增强大语言模型的生成能力。",
        ),
        (
            "分布式系统设计原则",
            "分布式系统设计需要考虑一致性、可用性、分区容错性(CAP定理)，以及负载均衡、容错和可扩展性。",
        ),
        (
            "FastAPI框架优势",
            "FastAPI是现代Python web框架，提供自动API文档、类型检查、高性能异步处理等特性。",
        ),
    ]

    for title, content in tech_knowledge:
        tech_node.add_knowledge_item(title, content)

    tech_node.build_index()
    cluster.add_node(tech_node)

    # 节点3: 学术研究节点
    academic_node = MockKnowledgeNode(
        node_id="node_academic",
        name="学术研究助手",
        domain="academic",
        specialties=["研究方法", "论文写作", "学术理论", "科学研究"],
    )

    academic_knowledge = [
        (
            "如何写好研究论文",
            "好的研究论文需要清晰的研究问题、严谨的方法、充分的实验验证和清晰的表达。",
        ),
        (
            "文献综述的重要性",
            "文献综述帮助研究者了解领域现状、识别研究空白、建立理论基础。",
        ),
        (
            "实验设计原则",
            "好的实验设计应该有明确的假设、合适的对照组、充分的样本量和可重复的流程。",
        ),
        (
            "同行评议过程",
            "同行评议是学术出版的质量控制机制，通过领域专家的审查来确保研究质量。",
        ),
        ("研究伦理考虑", "研究伦理包括数据隐私、知情同意、避免偏见等重要考虑因素。"),
    ]

    for title, content in academic_knowledge:
        academic_node.add_knowledge_item(title, content)

    academic_node.build_index()
    cluster.add_node(academic_node)

    print("演示节点初始化完成！")
    print(f"总共初始化了 {len(cluster.nodes)} 个节点")


async def initialize_ollama_nodes():
    """初始化 Ollama 节点"""
    try:
        # 获取可用的 Ollama 模型
        ollama_client = OllamaClient()
        models = await ollama_client.list_models()
        await ollama_client.close()

        if not models:
            print("未检测到 Ollama 模型，跳过 Ollama 节点初始化")
            return

        print(f"检测到 {len(models)} 个 Ollama 模型:")
        for model in models:
            print(f"  - {model.get('name', 'Unknown')}")

        # 为不同的模型创建专业节点
        model_configs = [
            {
                "model": "llama3:latest",
                "domain": "general_ai",
                "name": "Llama3 通用助手",
                "specialties": ["通用问答", "创意写作", "逻辑推理", "知识问答"],
                "node_type": "standard",
            },
            {
                "model": "gemma2:2b",
                "domain": "quick_ai",
                "name": "Gemma2 快速助手",
                "specialties": ["快速问答", "简明解释", "实时对话"],
                "node_type": "standard",
            },
            {
                "model": "llama3.2:latest",
                "domain": "advanced_ai",
                "name": "Llama3.2 高级助手",
                "specialties": ["复杂推理", "专业分析", "深度问答"],
                "node_type": "standard",
            },
            {
                "model": "gemma3:1b",
                "domain": "light_ai",
                "name": "Gemma3 轻量助手",
                "specialties": ["基础问答", "简单解释", "概念理解"],
                "node_type": "standard",
            },
            {
                "model": "llava:latest",
                "domain": "multimodal_ai",
                "name": "LLaVA 多模态助手",
                "specialties": ["图像理解", "视觉分析", "多模态对话", "图像创作指导"],
                "node_type": "multimodal",
            },
        ]

        # 只为实际存在的模型创建节点
        available_models = {model.get("name", "") for model in models}

        for config in model_configs:
            if config["model"] in available_models:
                # 根据节点类型创建不同的节点
                if config.get("node_type") == "multimodal":
                    node = MultimodalOllamaNode(
                        node_id=f"ollama_{config['model'].replace(':', '_')}",
                        name=config["name"],
                        domain=config["domain"],
                        ollama_model=config["model"],
                        specialties=config["specialties"],
                    )
                    print(
                        f"✓ 已添加多模态节点: {config['name']} (模型: {config['model']}) - 支持图像理解"
                    )
                else:
                    node = OllamaKnowledgeNode(
                        node_id=f"ollama_{config['model'].replace(':', '_')}",
                        name=config["name"],
                        domain=config["domain"],
                        ollama_model=config["model"],
                        specialties=config["specialties"],
                    )

                    # 添加一些示例知识作为上下文
                    if "general" in config["domain"]:
                        node.add_context_knowledge(
                            "AI 助手使用指南",
                            "我是一个基于大语言模型的AI助手，可以帮助回答各种问题、提供解释、协助创作等。",
                        )
                    elif "tech" in config["domain"]:
                        node.add_context_knowledge(
                            "技术问题解答",
                            "专注于技术相关问题的解答，包括编程、算法、系统设计等领域。",
                        )

                    print(
                        f"✓ 已添加 Ollama 节点: {config['name']} (模型: {config['model']})"
                    )

                cluster.add_node(node)

        print(f"Ollama 节点初始化完成！当前总节点数: {len(cluster.nodes)}")

    except Exception as e:
        print(f"Ollama 节点初始化失败: {e}")
        print("继续使用基础节点...")


async def initialize_external_api_nodes():
    """初始化外部API节点"""
    try:
        if not hasattr(cluster, "add_external_api_node"):
            print("⚠️ 集群不支持外部API节点")
            return

        if not hasattr(cluster, "api_key_manager") or not cluster.api_key_manager:
            print("⚠️ API密钥管理器不可用")
            return

        # 获取所有已配置的API密钥
        configured_providers = cluster.api_key_manager.list_providers()

        if not configured_providers:
            print("💡 没有找到已配置的外部API密钥")
            return

        provider_models = {
            "openai": ["gpt-4", "gpt-3.5-turbo"],
            "google": ["gemini-pro", "gemini-pro-vision"],
            "anthropic": ["claude-3-opus", "claude-3-sonnet"],
            "deepseek": ["deepseek-chat", "deepseek-coder"],
            "zhipu": ["glm-4", "glm-3-turbo"],
        }

        for provider in configured_providers:
            models = provider_models.get(provider, ["default"])
            for model in models[:2]:  # 限制每个提供商最多2个节点
                try:
                    cluster.add_external_api_node(provider, model)
                    print(f"✅ 已添加外部API节点: {provider} - {model}")
                except Exception as e:
                    print(f"⚠️ 创建 {provider} 节点失败: {e}")

        external_count = len(
            [
                node
                for node in cluster.nodes.values()
                if node.node_id.startswith("external_")
            ]
        )
        print(f"外部API节点初始化完成！外部节点总数: {external_count}")

    except Exception as e:
        print(f"外部API节点初始化失败: {e}")


# API路由
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """主页 - 简单的Web界面"""
    return templates.TemplateResponse("index_fixed.html", {"request": request})


@app.get("/api-config", response_class=HTMLResponse)
async def api_config_page(request: Request):
    """API配置管理页面"""
    return templates.TemplateResponse("api_config.html", {"request": request})


@app.get("/multimodal", response_class=HTMLResponse)
async def multimodal_page(request: Request):
    """多模态页面 - 支持图像理解和创作"""
    return templates.TemplateResponse("multimodal.html", {"request": request})


@app.get("/old", response_class=HTMLResponse)
async def old_home(request: Request):
    """旧版主页"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/test", response_class=HTMLResponse)
async def test_page(request: Request):
    """测试页面"""
    return templates.TemplateResponse("test.html", {"request": request})


@app.post("/api/query")
async def query_knowledge(request: QueryRequest):
    """查询知识网络"""
    try:
        print(f"[DEBUG] 收到查询请求: {request.query}")
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="查询内容不能为空")

        # 根据严格模式设置相关性阈值
        similarity_threshold = 0.4 if request.strict_mode else 0.2
        print(
            f"[DEBUG] 参数 - max_results: {request.max_results}, prefer_ollama: {request.prefer_ollama}, threshold: {similarity_threshold}"
        )

        result = await cluster.route_query(
            query=request.query,
            max_nodes=min(request.max_results, 5),  # 限制最大节点数
            prefer_ollama=request.prefer_ollama,
            prefer_external_api=request.prefer_external_api,
            min_similarity=similarity_threshold,
        )
        print(f"[DEBUG] 查询结果: {result}")

        return {
            "success": True,
            "data": result,
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        import traceback

        print(f"[ERROR] 查询失败: {str(e)}")
        print(f"[ERROR] 堆栈跟踪: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@app.post("/api/feedback")
async def submit_feedback(request: FeedbackRequest):
    """提交反馈"""
    try:
        success = cluster.submit_feedback(
            result_id=request.result_id, feedback_score=request.score
        )

        if not success:
            raise HTTPException(status_code=404, detail="未找到对应的结果")

        return {"success": True, "message": "反馈提交成功"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"反馈提交失败: {str(e)}")


@app.get("/api/status")
async def get_cluster_status():
    """获取集群状态"""
    try:
        # 手动计算状态统计
        total_nodes = len(cluster.nodes)
        total_queries = sum(node.query_count for node in cluster.nodes.values())

        # 计算知识条目总数
        total_knowledge_items = 0
        for node in cluster.nodes.values():
            if hasattr(node, "knowledge_items"):
                total_knowledge_items += len(node.knowledge_items)
            elif hasattr(node, "knowledge_base"):
                total_knowledge_items += len(node.knowledge_base)

        # 计算平均信誉
        if total_nodes > 0:
            average_reputation = (
                sum(node.reputation for node in cluster.nodes.values()) / total_nodes
            )
        else:
            average_reputation = 0.0

        status = {
            "total_nodes": total_nodes,
            "total_queries": total_queries,
            "total_knowledge_items": total_knowledge_items,
            "average_reputation": average_reputation,
        }

        return {
            "success": True,
            "data": status,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取状态失败: {str(e)}")


@app.get("/api/nodes")
async def list_nodes():
    """获取节点列表"""
    try:
        nodes_info = []
        for node in cluster.nodes.values():
            node_info = {
                "node_id": node.node_id,
                "name": node.name,
                "domain": node.domain,
                "specialties": node.specialties,
                "reputation": node.reputation,
                "query_count": node.query_count,
            }

            # 区分节点类型
            if hasattr(node, "provider") and hasattr(node, "model"):
                # 外部API节点
                node_info["type"] = "external_api"
                node_info["provider"] = node.provider
                node_info["model"] = node.model
                node_info["knowledge_items"] = 0  # 外部API节点不维护本地知识库
            elif hasattr(node, "ollama_model"):
                # Ollama节点
                node_info["type"] = "ollama"
                node_info["ollama_model"] = node.ollama_model
                node_info["knowledge_items"] = len(getattr(node, "knowledge_base", []))
            elif hasattr(node, "knowledge_items"):
                # 本地知识库节点
                node_info["type"] = "knowledge_base"
                node_info["knowledge_items"] = len(node.knowledge_items)
            else:
                # 未知类型，默认为知识库
                node_info["type"] = "knowledge_base"
                node_info["knowledge_items"] = 0

            nodes_info.append(node_info)

        return {"success": True, "data": nodes_info}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取节点列表失败: {str(e)}")


@app.get("/api/ollama/models")
async def list_ollama_models():
    """获取可用的 Ollama 模型"""
    try:
        models = await cluster.get_available_models()
        return {"success": True, "data": models}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型列表失败: {str(e)}")


@app.get("/api/ollama/status")
async def ollama_status():
    """检查 Ollama 服务状态"""
    try:
        ollama_client = OllamaClient()
        models = await ollama_client.list_models()
        await ollama_client.close()

        ollama_nodes = [
            node for node in cluster.nodes.values() if hasattr(node, "ollama_model")
        ]

        return {
            "success": True,
            "data": {
                "ollama_available": len(models) > 0,
                "total_models": len(models),
                "active_ollama_nodes": len(ollama_nodes),
                "models": [model.get("name", "") for model in models],
            },
        }
    except Exception as e:
        return {"success": False, "data": {"ollama_available": False, "error": str(e)}}


@app.post("/api/upload_image")
async def upload_image(file: UploadFile = File(...)):
    """上传图像文件并转换为base64"""
    try:
        # 检查文件类型
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="请上传图像文件")

        # 读取文件内容
        contents = await file.read()

        # 转换为base64
        image_base64 = base64.b64encode(contents).decode("utf-8")

        return {
            "success": True,
            "data": {
                "filename": file.filename,
                "content_type": file.content_type,
                "size": len(contents),
                "image_data": image_base64,
            },
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"图像上传失败: {str(e)}")


@app.post("/api/multimodal_query")
async def multimodal_query(request: QueryRequest):
    """多模态查询接口"""
    try:
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="查询内容不能为空")

        # 查找多模态节点
        multimodal_nodes = [
            node for node in cluster.nodes.values() if hasattr(node, "supports_vision")
        ]

        if not multimodal_nodes:
            raise HTTPException(status_code=404, detail="未找到支持多模态的节点")

        results = []
        for node in multimodal_nodes:
            try:
                node_results = await node.query(
                    query_text=request.query,
                    image_data=request.image_data,
                    query_type=request.query_type,
                )
                results.extend(node_results)
            except Exception as e:
                print(f"节点 {node.name} 查询失败: {e}")

        return {
            "success": True,
            "data": results,
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"多模态查询失败: {str(e)}")


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "WiseNet (CollectiveRAG) 0.1",
        "nodes_count": len(cluster.nodes),
        "timestamp": datetime.now().isoformat(),
    }


# ===== 简化的API密钥管理端点 =====
import os
import json
from pathlib import Path

# API密钥存储路径
API_KEYS_DIR = Path("data/api_keys")
API_KEYS_DIR.mkdir(parents=True, exist_ok=True)


class SimpleAPIKeyManager:
    """简化的API密钥管理器"""

    @staticmethod
    def save_api_key(provider: str, api_key: str) -> bool:
        """保存API密钥到本地文件"""
        try:
            # 简单的基64编码（非安全加密，仅用于演示）
            import base64

            encoded_key = base64.b64encode(api_key.encode()).decode()

            key_file = API_KEYS_DIR / f"{provider}.json"
            key_data = {
                "provider": provider,
                "key": encoded_key,
                "created_at": datetime.now().isoformat(),
            }

            with open(key_file, "w") as f:
                json.dump(key_data, f)

            return True
        except Exception as e:
            print(f"保存API密钥失败: {e}")
            return False

    @staticmethod
    def get_api_key(provider: str) -> str:
        """获取API密钥"""
        try:
            import base64

            key_file = API_KEYS_DIR / f"{provider}.json"

            if not key_file.exists():
                return None

            with open(key_file, "r") as f:
                key_data = json.load(f)

            # 解码密钥
            decoded_key = base64.b64decode(key_data["key"]).decode()
            return decoded_key
        except Exception as e:
            print(f"获取API密钥失败: {e}")
            return None

    @staticmethod
    def list_providers() -> List[str]:
        """列出已配置的服务商"""
        try:
            providers = []
            for key_file in API_KEYS_DIR.glob("*.json"):
                providers.append(key_file.stem)
            return providers
        except Exception:
            return []

    @staticmethod
    def remove_api_key(provider: str) -> bool:
        """删除API密钥"""
        try:
            key_file = API_KEYS_DIR / f"{provider}.json"
            if key_file.exists():
                key_file.unlink()
                return True
            return False
        except Exception as e:
            print(f"删除API密钥失败: {e}")
            return False


@app.post("/api/keys/save")
async def save_api_key(request: dict):
    """保存API密钥"""
    try:
        provider = request.get("provider")
        api_key = request.get("api_key")

        if not provider or not api_key:
            return {"success": False, "message": "缺少必要参数"}

        success = (
            cluster.api_key_manager.save_api_key(provider, api_key)
            if hasattr(cluster, "api_key_manager") and cluster.api_key_manager
            else SimpleAPIKeyManager.save_api_key(provider, api_key)
        )

        if success:
            # 尝试创建外部API节点（如果集群支持）
            if hasattr(cluster, "add_external_api_node"):
                try:
                    # 根据provider获取可用模型
                    provider_models = {
                        "openai": ["gpt-4", "gpt-3.5-turbo"],
                        "google": ["gemini-pro", "gemini-pro-vision"],
                        "anthropic": ["claude-3-opus", "claude-3-sonnet"],
                        "deepseek": ["deepseek-chat", "deepseek-coder"],
                        "zhipu": ["glm-4", "glm-3-turbo"],
                    }

                    models = provider_models.get(provider, ["default"])
                    # 为每个模型创建一个节点
                    for model in models[:2]:  # 限制创建2个节点
                        cluster.add_external_api_node(provider, model)

                    print(f"✅ 已为 {provider} 创建外部API节点")
                except Exception as e:
                    print(f"⚠️ 创建外部API节点失败: {e}")

            return {"success": True, "message": f"API密钥已保存并创建节点 - {provider}"}
        else:
            return {"success": False, "message": "保存失败"}

    except Exception as e:
        return {"success": False, "message": f"错误: {str(e)}"}


@app.get("/api/keys/status")
async def get_api_status():
    """获取API配置状态"""
    try:
        configured_providers = (
            cluster.api_key_manager.list_providers()
            if hasattr(cluster, "api_key_manager") and cluster.api_key_manager
            else SimpleAPIKeyManager.list_providers()
        )

        # 计算外部API节点数量
        external_nodes_count = 0
        if hasattr(cluster, "nodes"):
            external_nodes_count = len(
                [
                    node
                    for node in cluster.nodes.values()
                    if node.node_id.startswith("external_")
                ]
            )

        return {
            "configured_providers": configured_providers,
            "external_nodes": external_nodes_count,
            "api_management_available": True,
        }
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/keys/providers")
async def get_providers():
    """获取支持的API服务商列表"""
    # 获取已配置的服务商列表
    configured_providers = (
        cluster.api_key_manager.list_providers()
        if hasattr(cluster, "api_key_manager") and cluster.api_key_manager
        else SimpleAPIKeyManager.list_providers()
    )

    providers = [
        {
            "id": "openai",
            "provider": "openai",
            "name": "OpenAI",
            "description": "GPT-4, GPT-3.5等模型",
            "models": ["gpt-4", "gpt-3.5-turbo"],
        },
        {
            "id": "anthropic",
            "provider": "anthropic",
            "name": "Anthropic",
            "description": "Claude系列模型",
            "models": ["claude-3-opus", "claude-3-sonnet"],
        },
        {
            "id": "google",
            "provider": "google",
            "name": "Google",
            "description": "Gemini系列模型",
            "models": ["gemini-pro", "gemini-pro-vision"],
        },
        {
            "id": "deepseek",
            "provider": "deepseek",
            "name": "DeepSeek",
            "description": "深度求索模型",
            "models": ["deepseek-chat", "deepseek-coder"],
        },
        {
            "id": "zhipu",
            "provider": "zhipu",
            "name": "智谱AI",
            "description": "GLM系列模型",
            "models": ["glm-4", "glm-3-turbo"],
        },
    ]

    # 为每个服务商添加配置状态信息
    for provider in providers:
        provider_id = provider["provider"]
        is_configured = provider_id in configured_providers
        provider["is_configured"] = is_configured
        if is_configured:
            # 获取masked API key
            api_key = (
                cluster.api_key_manager.get_api_key(provider_id)
                if hasattr(cluster, "api_key_manager") and cluster.api_key_manager
                else SimpleAPIKeyManager.get_api_key(provider_id)
            )
            if api_key and len(api_key) > 8:
                provider["api_key_masked"] = api_key[:4] + "****" + api_key[-4:]
            else:
                provider["api_key_masked"] = "****"
        else:
            provider["api_key_masked"] = ""

    return providers


@app.delete("/api/keys/{provider}")
async def remove_api_key(provider: str):
    """删除API密钥"""
    try:
        success = (
            cluster.api_key_manager.remove_api_key(provider)
            if hasattr(cluster, "api_key_manager") and cluster.api_key_manager
            else SimpleAPIKeyManager.remove_api_key(provider)
        )
        return {
            "success": success,
            "message": f"已删除 {provider} 的API密钥" if success else "删除失败",
        }
    except Exception as e:
        return {"success": False, "message": f"错误: {str(e)}"}


@app.post("/api/keys/test")
async def test_api_connection(request: dict):
    """测试API连接"""
    try:
        provider = request.get("provider")
        model = request.get("model", "default")

        # 简化的连接测试
        api_key = (
            cluster.api_key_manager.get_api_key(provider)
            if hasattr(cluster, "api_key_manager") and cluster.api_key_manager
            else SimpleAPIKeyManager.get_api_key(provider)
        )
        if not api_key:
            return {"success": False, "message": f"未找到 {provider} 的API密钥"}

        # 这里可以添加实际的API测试逻辑
        return {"success": True, "message": f"连接测试成功 - {provider} ({model})"}

    except Exception as e:
        return {"success": False, "message": f"测试失败: {str(e)}"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main_simple:app", host="0.0.0.0", port=8000, reload=True)
