# WiseNet: 分布式协作检索增强生成系统

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com/GeoffreyWang1117/WiseNet/releases)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-green.svg)](https://fastapi.tiangolo.com/)
[![Ollama](https://img.shields.io/badge/Ollama-Integration-orange.svg)](https://ollama.ai/)

> **🚧 当前版本：0.1.0（概念验证版本）**  
> 演示分布式协作RAG概念，集成Ollama大语言模型和多模态AI的原型系统  
> **作者**: Geoffrey Wang (@GeoffreyWang1117)

**🌐 在线演示**: [https://geoffreywang1117.github.io/WiseNet/](https://geoffreywang1117.github.io/WiseNet/)  
**📖 系统文档**: [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md)  
**语言**: [English](README.md) | 中文

## 🌟 项目简介

WiseNet 是一个创新的分布式协作检索增强生成系统，旨在打破知识孤岛，建立跨组织的智能知识共享网络。本版本集成了先进的 Ollama 大语言模型和多模态AI功能。

### ✨ 核心特性 (v0.1.0)

- **📚 多源知识整合**: 本地知识库 + Ollama模型 + 外部API
- **🤖 5个Ollama模型**: Llama3、Gemma2、LLaVA多模态等
- **🌐 外部API集成**: OpenAI、Anthropic、Google Gemini、DeepSeek、智谱AI  
- **🎯 智能路由**: 基于相关度和用户偏好的节点选择
- **🔐 安全管理**: AES-256加密的API密钥存储
- **🐳 容器化部署**: Docker + Docker Compose 一键部署

## 🚀 快速开始

### 🐳 Docker 部署（推荐）

```bash
# 克隆项目
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet

# 一键启动
./docker-deploy.sh

# 访问服务
# 主页: http://localhost:8000
# API配置: http://localhost:8000/api-config
```

### 🏃‍♂️ 本地运行

```bash
# 克隆项目
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet

# 快速启动
./start.sh

# 或手动启动
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main_simple:app --host 0.0.0.0 --port 8000 --reload
```

## 🏗️ 系统架构

```
WiseNet
├── 📚 本地知识库节点 (3个)
│   ├── 通用知识助手
│   ├── 技术专家  
│   └── 学术研究助手
├── 🤖 Ollama模型节点 (5个)
│   ├── Llama3 (通用对话)
│   ├── Gemma2 (快速响应)
│   ├── Llama3.2 (高级推理)
│   ├── Gemma3 (轻量级)
│   └── LLaVA (多模态)
├── 🌐 外部API节点
│   ├── OpenAI (GPT-4/3.5)
│   ├── Anthropic (Claude-3)
│   ├── Google (Gemini)
│   ├── DeepSeek (专业编程)
│   └── 智谱AI (GLM系列)
└── 🔧 管理系统
    ├── 🎯 智能路由引擎
    ├── 🔐 密钥管理系统
    └── 🌐 Web管理界面
```

## 💡 使用指南

### 1. 智能查询

访问主页 `http://localhost:8000`，支持：

- **🔍 智能查询**: 输入问题，系统自动选择最优节点
- **⚙️ 偏好设置**: 优先使用Ollama或外部API
- **📊 结果展示**: 多源结果聚合，支持评分反馈

### 2. API管理

访问 `http://localhost:8000/api-config` 进行：

- **🔑 密钥管理**: 添加/删除外部API密钥
- **🧪 连接测试**: 验证API密钥有效性
- **📈 使用统计**: 查看节点使用情况

### 3. RESTful API

```bash
# 智能查询
POST /api/query
{
  "query": "什么是人工智能？",
  "prefer_external_api": true,
  "max_results": 5
}

# 节点管理
GET /api/nodes        # 节点列表
GET /api/status       # 系统状态
GET /api/keys/providers  # 服务商列表
```

## 🛠️ 配置说明

### Ollama 模型配置

确保已安装 [Ollama](https://ollama.ai/)，并拉取相应模型：

```bash
# 安装基础模型
ollama pull llama3:latest
ollama pull gemma2:2b
ollama pull llama3.2:latest

# 多模态模型（可选）
ollama pull llava:latest
```

### 外部API配置

在Web界面 `/api-config` 中添加API密钥：

- **OpenAI**: 需要有效的API密钥
- **Anthropic**: Claude API访问权限  
- **Google**: Gemini API密钥
- **DeepSeek**: 深度求索平台密钥
- **智谱AI**: 智谱开放平台密钥

## 📊 性能指标

### 当前节点配置
- **📚 本地知识库**: 3个专业节点
- **🤖 Ollama模型**: 5个不同特性的模型
- **🌐 外部API**: 5大主流服务商支持

### 响应性能
- **本地查询**: < 100ms (知识库检索)
- **Ollama推理**: 1-5秒 (取决于模型复杂度)
- **外部API**: 2-10秒 (取决于网络和服务商)
- **并发支持**: 异步多节点并行查询

## 🔧 开发指南

### 项目结构

```
WiseNet/
├── app/
│   ├── main_simple.py          # 主应用入口
│   ├── core/
│   │   ├── simple_nodes.py     # 节点管理
│   │   ├── api_key_manager.py  # 密钥管理
│   │   └── external_api.py     # 外部API客户端
│   ├── api/routes/             # API路由
│   └── templates/              # Web模板
├── docs/
│   ├── demo/                   # GitHub Pages演示
│   └── *.md                    # 文档文件
├── docker-compose.simple.yml   # Docker配置
├── start.sh                    # 启动脚本
└── requirements.txt            # 依赖文件
```

### 添加新的节点类型

```python
# 继承基础节点类
class CustomNode(MockKnowledgeNode):
    def __init__(self, node_id: str, name: str):
        super().__init__(node_id, name, "custom", ["specialty1", "specialty2"])
    
    async def query(self, query_text: str, top_k: int = 5):
        # 实现自定义查询逻辑
        pass

# 在启动时添加节点
cluster.add_node(CustomNode("custom_1", "自定义节点"))
```

## 🗺️ 发展路线

### v0.1.0 基础版 ✅
- [x] 多源知识整合
- [x] Ollama集成
- [x] 外部API支持
- [x] Docker部署
- [x] Web界面

### v0.2.0 增强版 🔄
- [ ] 查询缓存系统
- [ ] 上下文记忆
- [ ] 性能监控
- [ ] 用户管理

### v0.3.0 智能版 📋
- [ ] 个性化推荐
- [ ] 自动摘要
- [ ] 多轮对话
- [ ] A/B测试

### v1.0.0 企业版 🎯
- [ ] 分布式集群
- [ ] 插件生态
- [ ] 企业级安全
- [ ] 商业化支持

## 🤝 贡献指南

我们欢迎所有形式的贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 贡献类型
- 🐛 Bug报告和修复
- ✨ 新功能开发
- 📝 文档改进
- 🧪 测试用例
- 🎨 UI/UX优化

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Web框架
- [Ollama](https://ollama.ai/) - 本地大语言模型运行环境
- [Bootstrap](https://getbootstrap.com/) - 响应式UI框架
- 所有外部API服务商的技术支持

## 📞 联系方式

- **作者**: Geoffrey Wang (@GeoffreyWang1117)
- **项目**: [GitHub Repository](https://github.com/GeoffreyWang1117/WiseNet)
- **演示**: [Live Demo](https://geoffreywang1117.github.io/WiseNet/)
- **反馈**: [Issues](https://github.com/GeoffreyWang1117/WiseNet/issues)

---

⭐ 如果这个项目对你有帮助，请给我们一个星标！

*WiseNet - 让智能查询更加智能*
