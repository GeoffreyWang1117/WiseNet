# WiseNet (CollectiveRAG) 0.1 版本规划

## 🎯 概念验证版本说明
WiseNet (CollectiveRAG) 0.1 是一个**概念验证(PoC)版本**，目标是在单机环境下演示分布式协作RAG的核心理念，为后续真正的分布式部署打下基础。

## 💻 硬件配置优势
- **CPU**: AMD 5950X (16核32线程) - 支持高并发查询处理
- **内存**: 128GB DDR4 - 可以同时加载多个大模型
- **GPU**: 双RTX 3090 (48GB显存) - 本地部署多个LLM和嵌入模型

## 🏗️ 0.1版本架构

### 简化架构设计
```
┌─────────────────────────────────────────────────────────┐
│                 WiseNet (CollectiveRAG) 0.1                    │
├─────────────────────────────────────────────────────────┤
│  FastAPI Server (端口: 8000)                           │
│  ┌─────────────────┐  ┌─────────────────┐               │
│  │   Mock Node A   │  │   Mock Node B   │               │
│  │  (通用知识)      │  │  (技术专家)      │  + 更多节点    │
│  │                 │  │                 │               │
│  │ • FAISS向量库   │  │ • FAISS向量库   │               │
│  │ • 本地嵌入模型   │  │ • 本地嵌入模型   │               │
│  │ • 模拟专业度     │  │ • 模拟专业度     │               │
│  └─────────────────┘  └─────────────────┘               │
├─────────────────────────────────────────────────────────┤
│                 核心路由器                               │
│  • 查询分析 • 节点选择 • 结果聚合 • 信誉计算           │
├─────────────────────────────────────────────────────────┤
│          SQLite数据库 + 内存缓存                        │
└─────────────────────────────────────────────────────────┘
```

## 🎯 核心功能范围

### ✅ 包含功能
1. **模拟分布式节点**：在单机上模拟3-5个不同专业的知识节点
2. **智能查询路由**：根据查询内容路由到最合适的节点
3. **结果聚合排序**：基于相似度和节点"信誉"的综合排序
4. **简单信誉系统**：基于查询成功率的动态评分
5. **Web API接口**：完整的REST API供测试
6. **简单Web界面**：基础的查询和结果展示界面

### ❌ 暂不包含
1. 真实的网络分布式通信
2. 复杂的联邦学习
3. 高可用和负载均衡
4. 企业级安全特性
5. 大规模部署相关功能

## 🛠️ 技术选型优化

### 核心变更
- **数据库**: PostgreSQL → **SQLite** (快速启动，无需配置)
- **向量数据库**: Milvus → **FAISS** (本地化，无需额外服务)
- **缓存**: Redis → **内存缓存** (简化部署)
- **容器化**: 暂时去除Docker (直接本地运行)

### 保留技术
- FastAPI + Python (开发效率高)
- Sentence Transformers (嵌入模型)
- 本地LLM (利用双3090优势)

## 📊 演示数据设计

### 模拟知识节点
1. **通用知识节点**: 维基百科类通用问答
2. **技术专家节点**: 编程、AI、系统架构
3. **学术研究节点**: 论文、研究方法
4. **商业分析节点**: 市场、商业模式
5. **创意设计节点**: UI/UX、产品设计

### 测试数据集
每个节点准备100-500条高质量的Q&A对，涵盖不同领域和难度级别。

## 🚀 30天开发计划

### Week 1: 基础框架 (MVP核心)
- [ ] 简化的FastAPI应用结构
- [ ] SQLite数据库和基础模型
- [ ] 单节点RAG实现(FAISS + Sentence Transformers)
- [ ] 基础查询API

### Week 2: 多节点模拟
- [ ] 多节点架构设计
- [ ] 节点间的模拟通信
- [ ] 简单的路由算法
- [ ] 结果聚合逻辑

### Week 3: 智能化增强
- [ ] 基于内容的节点选择
- [ ] 动态信誉评分系统
- [ ] 用户反馈机制
- [ ] 查询优化

### Week 4: 界面和完善
- [ ] 简单的Web查询界面
- [ ] 节点状态监控面板
- [ ] API文档完善
- [ ] 演示数据准备

## 💡 技术实现要点

### 1. 模拟分布式的本地实现
```python
class MockKnowledgeNode:
    def __init__(self, node_id, domain, data_path):
        self.node_id = node_id
        self.domain = domain
        self.vectorstore = FAISS.load_local(data_path)
        self.reputation = 0.5  # 初始信誉
        
    async def query(self, text, top_k=5):
        # 模拟网络延迟
        await asyncio.sleep(random.uniform(0.1, 0.5))
        results = self.vectorstore.similarity_search(text, k=top_k)
        return results
```

### 2. 简化的信誉计算
```python
def update_reputation(node_id, user_rating):
    # 简单的加权平均
    current = nodes[node_id].reputation
    new_reputation = current * 0.9 + user_rating * 0.1
    nodes[node_id].reputation = max(0.1, min(1.0, new_reputation))
```

### 3. 快速部署脚本
```bash
#!/bin/bash
# setup.sh
echo "Setting up WiseNet (CollectiveRAG) 0.1..."
pip install -r requirements-simple.txt
python scripts/prepare_demo_data.py
python scripts/init_database.py
echo "Ready to run: python -m uvicorn app.main:app --reload"
```

## 📈 演示场景设计

### 场景1: 跨领域查询展示
**查询**: "如何设计一个高并发的机器学习推理系统？"
**期望**: 路由到技术专家节点和架构设计节点，展示跨节点协作

### 场景2: 信誉系统演示  
**流程**: 
1. 新节点信誉=0.5
2. 用户给好评 → 信誉上升至0.7
3. 后续查询优先路由到该节点

### 场景3: 节点专业度展示
**查询**: "什么是Transformer注意力机制？"
**展示**: 学术节点返回论文级详细解释，技术节点返回实现代码

## 🎬 GitHub发布策略

### README 0.1版本重点
1. **一键运行**: 提供简单的setup脚本
2. **在线演示**: 部署到个人服务器供人体验
3. **视频演示**: 录制5分钟核心功能演示
4. **技术博客**: 发布"分布式RAG的思考与实践"

### 发布时机
- 完成核心功能后立即发布
- 标注"0.1 PoC版本"
- 在README中说明后续规划
- 鼓励社区反馈和贡献

## 💪 充分利用硬件优势

### 双GPU利用
```python
# GPU 0: 专门处理嵌入模型
embedding_model = SentenceTransformer('model').to('cuda:0')

# GPU 1: 专门处理生成模型  
llm = AutoModel.from_pretrained('llama2').to('cuda:1')
```

### 大内存优势
- 同时加载多个向量数据库到内存
- 缓存热门查询结果
- 预加载多种嵌入模型

### 多核CPU利用
- 并行处理多节点查询
- 异步I/O优化
- 多进程向量计算

这个0.1版本计划更加务实，能够在30天内完成一个可演示、可体验的原型，为后续的真正分布式版本打下基础！
