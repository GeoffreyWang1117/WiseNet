# WiseNet (CollectiveRAG) 项目架构与实现

## 📋 项目概述

WiseNet (CollectiveRAG，分布式协作检索增强生成系统）是一个创新的RAG架构，旨在解决传统RAG系统的关键问题：

### 🎯 解决的核心问题

1. **知识孤岛问题**
   - 传统RAG系统各自为政，无法共享知识
   - WiseNet建立分布式知识网络，实现知识互联互通

2. **质量控制问题** 
   - 缺乏有效的知识质量评估机制
   - 引入协作式验证和信誉评分系统

3. **专业性不足问题**
   - 无法识别和利用领域专家资源
   - 智能路由到专业节点，提升回答质量

4. **实时性问题**
   - 知识更新滞后，同步困难
   - 实现近实时的知识传播机制

### 💡 核心创新点

1. **联邦RAG架构**：首个真正分布式的RAG系统
2. **信誉驱动路由**：基于节点历史表现的智能路由
3. **协作式质量保障**：社区驱动的知识验证机制
4. **自适应学习**：从用户反馈中持续优化系统性能

## 🏗️ 技术架构

### 系统层次结构

```
┌─────────────────────────────────────────────────────────────┐
│                    Client Applications                      │
├─────────────────────────────────────────────────────────────┤
│                      API Gateway                           │
├─────────────────────────────────────────────────────────────┤
│                  Collective Router                         │
│  • Query Analysis    • Node Selection    • Result Fusion   │
├─────────────────────────────────────────────────────────────┤
│                  Knowledge Network                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   Node A    │  │   Node B    │  │   Node C    │  ...    │
│  │ • Vector DB │  │ • Vector DB │  │ • Vector DB │         │
│  │ • Local RAG │  │ • Local RAG │  │ • Local RAG │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│                 Reputation System                          │
│  • Node Scoring   • Quality Tracking   • Trust Management  │
├─────────────────────────────────────────────────────────────┤
│               Infrastructure Layer                          │
│  • PostgreSQL    • Redis    • Vector DBs    • Monitoring   │
└─────────────────────────────────────────────────────────────┘
```

### 核心组件

#### 1. Collective Router（集体路由器）
**文件**: `app/services/collective_router.py`

**功能**:
- 查询分析和嵌入生成
- 基于信誉度的节点选择
- 并行查询多个知识节点
- 结果聚合和去重
- 用户反馈处理

**关键算法**:
```python
# 综合分数计算
composite_score = similarity_score * 0.7 + node_reputation * 0.3

# 节点选择策略
selected_nodes = filter_nodes_by_domain_and_reputation(
    all_nodes, 
    min_reputation=0.5,
    domain=query_domain
)
```

#### 2. Knowledge Node（知识节点）
每个知识节点都是一个独立的RAG系统，包含：
- 本地向量数据库
- 嵌入模型和LLM
- 节点特定的专业知识
- 与集体路由器的通信接口

#### 3. Reputation Manager（信誉管理器）
**文件**: `app/services/reputation_manager.py`（待实现）

**功能**:
- 基于查询成功率的动态信誉计算
- 用户反馈驱动的信誉调整
- 信誉历史记录和趋势分析
- 防作弊机制

**信誉计算公式**:
```
新信誉 = 旧信誉 * 0.9 + (成功率 * 0.6 + 用户评分 * 0.4) * 0.1
```

#### 4. Node Manager（节点管理器）
**文件**: `app/services/node_manager.py`（待实现）

**功能**:
- 节点注册和发现
- 健康检查和状态监控
- 负载均衡
- 节点能力管理

## 📊 数据模型

### 核心实体

#### KnowledgeNode（知识节点）
```python
{
    "id": "node-uuid",
    "name": "专家节点-AI研究",
    "endpoint_url": "https://ai-expert.example.com/api",
    "node_type": "expert",
    "reputation_score": 0.85,
    "capabilities": {
        "domains": ["machine_learning", "deep_learning"],
        "languages": ["zh", "en"],
        "specialties": ["computer_vision", "nlp"]
    }
}
```

#### QueryLog（查询日志）
```python
{
    "query_id": "query-uuid",
    "query_text": "什么是Transformer架构？",
    "target_nodes": ["node-1", "node-2"],
    "results_count": 5,
    "response_time_ms": 1200,
    "user_feedback": {
        "rating": 4.5,
        "helpful_votes": 8
    }
}
```

## 🚀 API 设计

### 查询接口
```http
POST /api/v1/query/search
Content-Type: application/json

{
    "query": "解释深度学习中的注意力机制",
    "domain": "machine_learning",
    "max_results": 10,
    "similarity_threshold": 0.7,
    "require_expert": true
}
```

### 响应格式
```json
{
    "query_id": "uuid",
    "results": [
        {
            "id": "result-1",
            "title": "注意力机制详解",
            "content": "注意力机制是...",
            "similarity_score": 0.92,
            "source_node_id": "expert-node-1",
            "node_reputation": 0.85,
            "domain": "machine_learning"
        }
    ],
    "total_nodes_queried": 3,
    "response_time_ms": 1200,
    "aggregation_method": "weighted_similarity_reputation"
}
```

### 节点管理接口
```http
GET /api/v1/nodes/                    # 获取节点列表
GET /api/v1/nodes/{node_id}          # 获取节点详情
POST /api/v1/nodes/{node_id}/register # 注册新节点
PUT /api/v1/nodes/{node_id}          # 更新节点信息
POST /api/v1/nodes/{node_id}/heartbeat # 节点心跳
```

### 信誉系统接口
```http
GET /api/v1/reputation/nodes/{node_id}    # 获取节点信誉
GET /api/v1/reputation/leaderboard        # 信誉排行榜
POST /api/v1/reputation/update            # 更新信誉（内部API）
```

## 🔄 工作流程

### 1. 查询处理流程
```mermaid
graph TD
    A[用户查询] --> B[查询分析]
    B --> C[节点选择]
    C --> D[并行查询]
    D --> E[结果聚合]
    E --> F[返回结果]
    F --> G[记录日志]
    G --> H[等待反馈]
    H --> I[更新信誉]
```

### 2. 节点信誉更新流程
```mermaid
graph TD
    A[查询完成] --> B[收集反馈]
    B --> C[计算分数变化]
    C --> D[更新节点信誉]
    D --> E[记录变更历史]
    E --> F[通知相关节点]
```

## 📈 性能优化策略

### 1. 查询优化
- **并行查询**: 同时查询多个节点
- **结果缓存**: Redis缓存热门查询结果
- **智能路由**: 优先选择高信誉节点

### 2. 网络优化
- **连接池**: 复用HTTP连接
- **压缩传输**: gzip压缩API响应
- **CDN加速**: 静态资源分发

### 3. 数据库优化
- **索引优化**: 查询字段建立复合索引
- **读写分离**: 查询和写入分离
- **分片存储**: 大规模数据分片存储

## 🔒 安全与隐私

### 1. 数据安全
- **传输加密**: HTTPS + TLS 1.3
- **访问控制**: JWT令牌认证
- **数据脱敏**: 敏感信息脱敏处理

### 2. 隐私保护
- **联邦学习**: 数据不离开本地节点
- **差分隐私**: 查询结果添加噪声
- **最小化原则**: 只传输必要信息

### 3. 防攻击措施
- **速率限制**: 防止恶意请求
- **异常检测**: 识别异常查询模式
- **信誉防护**: 防止信誉操纵

## 📊 监控与运维

### 1. 系统监控
- **性能指标**: 响应时间、吞吐量、错误率
- **业务指标**: 查询成功率、节点活跃度
- **基础设施**: CPU、内存、磁盘、网络

### 2. 日志管理
- **结构化日志**: JSON格式统一日志
- **分级记录**: DEBUG/INFO/WARN/ERROR
- **中央收集**: ELK堆栈日志分析

### 3. 告警机制
- **阈值告警**: 指标超出阈值自动告警
- **异常检测**: AI驱动的异常模式识别
- **多渠道通知**: 邮件、短信、Slack等

## 🎯 未来发展方向

### 短期目标（3-6个月）
1. 完成核心功能开发
2. 建立初始知识节点网络
3. 发布MVP版本
4. 收集用户反馈

### 中期目标（6-12个月）
1. 扩展到100+知识节点
2. 实现自动化节点发现
3. 集成多种AI模型
4. 建立社区生态

### 长期目标（1-2年）
1. 成为行业标准协议
2. 支持千万级查询/日
3. 跨语言跨领域覆盖
4. 商业化产品落地

## 🤝 社区生态

### 1. 开发者社区
- GitHub仓库维护
- 技术文档和教程
- 开发者会议和研讨会
- 开源贡献激励

### 2. 用户社区
- 用户反馈收集
- 最佳实践分享
- 案例研究发布
- 用户支持论坛

### 3. 商业生态
- 企业版本开发
- 合作伙伴计划
- 专业服务提供
- 认证培训体系

---

这个架构设计展示了WiseNet (CollectiveRAG)如何通过分布式协作和信誉机制来解决传统RAG系统的痛点，为知识检索和生成领域带来革命性的改进。
