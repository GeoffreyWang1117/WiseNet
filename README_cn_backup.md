# WiseNet: 分布式协作检索增强生成系统

[![MIT License](https://img.shields├─────────────────────────────────────────────────────────────────────┤
│                        WiseNet 0.1 架构                           │
├─────────────────────────────────────────────────────────────────────┤/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com/GeoffreyWang1117/WiseNet/releases)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-green.svg)](https://fastapi.tiangolo.com/)
[![Ollama](https://img.shields.io/badge/Ollama-Integration-orange.svg)](https://ollama.ai/)

> **🚧 当前版本：0.1.0（概念验证版本）**  
> 演示分布式协作RAG概念，集成Ollama大语言模型和多模态AI的原型系统  
> **作者**: Geoffrey Wang (@GeoffreyWang1117)

**语言**: [English](README.md) | 中文

## 🌟 项目简介

WiseNet 是一个创新的分布式协作检索增强生成系统，旨在打破知识孤岛，建立跨组织的智能知识共享网络。本版本集成了先进的 Ollama 大语言模型和多模态AI功能。

### ✨ 核心特性 (v0.1.0)

- **🤖 混合节点系统**: 8个专业节点，包括传统知识库和Ollama大语言模型集成
- **🖼️ 多模态AI支持**: 集成LLaVA，支持图像分析和创意生成
- **🚀 智能查询路由**: 基于查询内容自动选择最优节点
- **📊 动态信誉系统**: 基于用户反馈的节点质量评分
- **⚡ 实时结果聚合**: 多节点结果的智能排序和去重
- **🎨 直观Web界面**: 简洁易用的查询界面，支持多模态交互
- **🔧 一键部署**: 简化的安装和启动流程

### 🧠 支持的AI模型

**传统知识节点:**
- 通用知识库（FAISS + Sentence Transformers）
- 技术专家节点（专业技术内容）
- 学术研究节点（研究导向内容）

**Ollama大语言模型节点:**
- **llama3**: 先进的通用语言模型
- **gemma2**: Google高效语言模型
- **llama3.2**: 增强功能的最新Llama变体
- **gemma3**: 下一代Gemma模型

**多模态AI节点:**
- **LLaVA (llava)**: 视觉-语言模型，支持图像分析和创意生成

## 🎯 解决的问题

### 传统RAG系统的痛点
1. **知识孤岛**: 不同组织的知识库无法互通
2. **质量参差**: 缺乏有效的质量控制机制
3. **专业性不足**: 无法识别领域专家和权威来源
4. **更新滞后**: 知识同步慢，时效性差

### WiseNet(CollectiveRAG)的创新解决方案
- 🌐 **协作网络**: 多节点知识协作，打破信息孤岛
- ✅ **信誉机制**: 基于用户反馈的动态质量评估
- 🎓 **智能路由**: 自动匹配最合适的专业节点
- 🔄 **实时协作**: 快速响应和结果聚合

## 🏗️ 系统架构 (v0.1.0)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    WiseNet (CollectiveRAG) 0.1 架构              │
├─────────────────────────────────────────────────────────────────────┤
│  FastAPI Web服务 (端口: 8000)                                      │
│  ┌────────────────┐ ┌────────────────┐ ┌────────────────┐          │
│  │ 知识节点       │ │ Ollama大语言   │ │ 多模态AI       │          │
│  │                │ │ 模型集成       │ │ (LLaVA)        │          │
│  │ •通用知识库    │ │ •llama3        │ │ •图像分析      │          │
│  │ •技术专家      │ │ •gemma2        │ │ •创意生成      │          │
│  │ •学术研究      │ │ •llama3.2      │ │ •Base64处理    │          │
│  │ •FAISS索引    │ │ •gemma3        │ │ •多模态        │          │
│  │ •信誉评分      │ │ •HTTP API      │ │ •Web界面       │          │
│  └────────────────┘ └────────────────┘ └────────────────┘          │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              增强路由器与反馈系统                           │   │
│  │  •智能节点选择  •相关性过滤                                │   │
│  │  •结果聚合     •动态信誉更新                                │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

## 🛠️ 技术栈

### 核心技术
- **FastAPI**: 高性能异步Web框架
- **Ollama**: 本地大语言模型推理服务器
- **Sentence Transformers**: 文本嵌入模型
- **FAISS**: 向量相似度搜索
- **httpx**: 异步HTTP客户端用于Ollama集成
- **Python 3.8+**: 主要开发语言

### AI/ML组件
- **all-MiniLM-L6-v2**: 高效嵌入模型
- **Ollama模型**: llama3, gemma2, llama3.2, gemma3, llava
- **LLaVA**: 视觉-语言多模态AI
- **Base64处理**: 图像编码/解码
- **异步并发**: 多节点并行查询

## 🚀 快速开始

### 前置要求
1. **安装Ollama**（必需）
   ```bash
   # 首先安装Ollama
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # 拉取所需模型
   ollama pull llama3
   ollama pull gemma2
   ollama pull llama3.2
   ollama pull gemma3
   ollama pull llava
   ```

### 🎬 一键安装（推荐）

```bash
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet

# 方法1: 智能安装（自动检测GPU）
./quick_start_fixed.sh

# 方法2: 仅CPU版本（如果GPU有问题）
./quick_start_cpu.sh

# 方法3: 原始脚本
./quick_start.sh
```

> **💡 推荐使用 `quick_start_fixed.sh`** - 包含完整的错误处理和回退机制

### 📋 手动安装步骤

1. **克隆仓库**
```bash
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet
```

2. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows
```

3. **安装依赖**
```bash
pip install -r requirements-simple.txt
```

4. **启动Ollama服务**（如果尚未运行）
```bash
ollama serve
```

5. **启动WiseNet(CollectiveRAG)服务**
```bash
python -m uvicorn app.main_simple:app --host 0.0.0.0 --port 8000 --reload
```

6. **访问应用**
- **本地访问**: http://localhost:8000
- **多模态界面**: http://localhost:8000/multimodal
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## 🌐 远程开发配置 (VSCode + SSH)

### 方式1: VSCode自动端口转发（推荐）
1. 启动服务后，VSCode会自动检测端口8000
2. 在VSCode底部面板的"端口"标签页中确认转发
3. 如果没有自动转发，手动添加：
   - 打开VSCode命令面板 (`Ctrl+Shift+P`)
   - 搜索 "Forward a Port"
   - 输入端口号: `8000`
   - 选择转发范围: "localhost"

### 方式2: 手动SSH隧道
```bash
# 在本地Windows命令行执行
ssh -L 8000:localhost:8000 username@your-workstation-ip

# 然后访问 http://localhost:8000
```

## 🎮 使用示例

### 1. 标准查询界面
1. 打开浏览器访问 `http://localhost:8000`
2. 输入查询如："解释Transformer架构"
3. 观察系统如何选择合适节点（传统知识库 + Ollama大语言模型）
4. 查看多源聚合结果
5. 对结果评分以更新节点信誉

### 2. 多模态AI界面
1. 访问 `http://localhost:8000/multimodal`
2. **图像分析**: 上传图像并提问
3. **创意生成**: 用文本提示请求图像创建
4. **混合模式**: 结合文本和图像进行综合分析

### 3. API示例
```python
import requests
import base64

# 标准文本查询
response = requests.post("http://localhost:8000/api/query", json={
    "query": "如何设计分布式系统？",
    "max_results": 5
})

# 带图像的多模态查询
with open("image.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

response = requests.post("http://localhost:8000/api/multimodal-query", json={
    "query": "分析这张图像",
    "image_data": image_data,
    "mode": "analysis"
})
```

### 4. 演示场景
- **跨领域查询**: "AI在医疗领域的应用"
- **技术深度查询**: "Transformer注意力机制实现"
- **学术研究查询**: "如何撰写高质量研究论文"
- **多模态分析**: 上传图表图像并请求解释
- **创意请求**: "创建一个未来主义城市的图像"

## 📊 节点性能与特性

### 传统知识节点
- **通用知识**: 广泛覆盖，高可靠性
- **技术专家**: 编程、系统设计、技术概念
- **学术研究**: 研究方法、学术写作

### Ollama大语言模型节点
- **llama3**: 复杂推理和详细解释能力优秀
- **gemma2**: 快速响应，适合直接查询
- **llama3.2**: 增强功能，平衡性能
- **gemma3**: 最新改进，优化推理

### 多模态AI节点（LLaVA）
- **图像分析**: 详细描述和解释
- **创意生成**: 文本到图像合成
- **视觉问答**: 回答关于上传图像的问题
- **混合媒体**: 结合文本和视觉信息

## 🔧 故障排除

### 常见问题与解决方案

#### 1. Ollama连接错误
```bash
# 检查Ollama是否运行
curl http://localhost:11434/api/tags

# 如果没有运行，启动Ollama
ollama serve

# 检查模型是否可用
ollama list
```

#### 2. 模型未找到
```bash
# 拉取缺失的模型
ollama pull llama3
ollama pull gemma2
ollama pull llava
```

#### 3. PyTorch CUDA安装问题
```bash
# 错误: torch>=2.1.0+cu121 语法错误
# 解决: 使用修复版启动脚本
./quick_start_fixed.sh
```

#### 4. GPU相关依赖安装失败
```bash
# 回退到CPU版本
./quick_start_cpu.sh
```

#### 5. 网络连接问题
```bash
# 使用国内镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements-simple.txt
```

#### 6. 多模态界面问题
```bash
# 检查LLaVA模型可用性
ollama pull llava

# 验证base64图像处理
curl -X POST "http://localhost:8000/api/multimodal-query" \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "image_data": "", "mode": "analysis"}'
```

## 📈 性能优化（充分利用强大硬件）

### 🖥️ 硬件适配
- **AMD 5950X**: 32核并行处理多节点查询
- **128GB内存**: 同时加载多个嵌入模型和向量索引
- **双RTX 3090**: GPU加速向量计算和大语言模型推理
- **CUDA 12.6**: 优化GPU计算能力

### ⚡ 优化特性
- 所有节点异步并发查询
- 频繁查询的内存缓存
- GPU加速向量计算
- Ollama模型预热和持久化
- 相关性阈值过滤

## 📁 项目结构

```
WiseNet/
├── app/
│   ├── core/
│   │   ├── simple_nodes.py        # 传统知识节点
│   │   └── ollama_integration.py  # Ollama大语言模型和多模态节点
│   ├── templates/
│   │   ├── index_fixed.html       # 主要Web界面
│   │   └── multimodal.html        # 多模态AI界面
│   └── main_simple.py             # FastAPI应用程序
├── .vscode/                       # VSCode远程开发配置
├── docs/
│   ├── architecture.md            # 详细架构文档
│   └── roadmap-v0.1.md           # 版本路线图
├── requirements-simple.txt        # 核心依赖
├── requirements-simple-cpu.txt    # 仅CPU依赖
├── quick_start_fixed.sh          # 推荐启动脚本
├── quick_start_cpu.sh            # CPU回退脚本
├── README.md                     # 英文文档
└── README_cn.md                  # 本文件（中文文档）
```

## 🔮 发展路线图

### v0.1.0（当前）- 概念验证 ✅
- ✅ 混合节点系统（传统+Ollama大语言模型）
- ✅ 多模态AI集成（LLaVA）
- ✅ 智能查询路由
- ✅ 动态信誉系统
- ✅ 综合Web界面
- ✅ 一键部署

### v0.2.0（计划中）- 真正分布式 🔄
- 🔄 跨网络节点通信
- 🔄 自动节点发现
- 🔄 负载均衡
- 🔄 故障容错
- 🔄 扩展Ollama模型支持

### v1.0.0（未来）- 生产就绪 🎯
- 🎯 企业级安全
- 🎯 大规模部署
- 🎯 联邦学习
- 🎯 商业功能
- 🎯 高级多模态功能

## 🤝 贡献指南

我们欢迎社区贡献！查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 🎯 待完成功能
- [ ] 更多Ollama模型集成
- [ ] 增强多模态功能
- [ ] GPU加速向量计算
- [ ] 高级信誉算法
- [ ] 查询历史分析
- [ ] 节点性能监控

### 🐛 问题报告
发现问题？请在 [Issues](https://github.com/GeoffreyWang1117/WiseNet/issues) 页面报告。

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 了解详情。

## 🙏 致谢

特别感谢：
- [Ollama](https://ollama.ai/) 提供优秀的本地大语言模型推理
- [LLaVA](https://llava-vl.github.io/) 提供多模态AI功能
- Sentence Transformers项目
- FAISS向量搜索库
- FastAPI框架

感谢所有为WiseNet做出贡献的开发者和社区成员！

## 📞 联系我们

- **项目主页**: https://github.com/GeoffreyWang1117/WiseNet
- **问题反馈**: https://github.com/GeoffreyWang1117/WiseNet/issues
- **讨论交流**: https://github.com/GeoffreyWang1117/WiseNet/discussions

---

**🌟 如果有帮助，请给个Star！**

如果WiseNet对您的研究或项目有帮助，请考虑给我们一个 ⭐ 星标，这对我们意义重大！

**🚧 注意**: 这是0.1概念验证版本，展示了与Ollama大语言模型和多模态AI的集成。生产使用请等待后续版本。
