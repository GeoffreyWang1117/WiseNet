# WiseNet: Distributed Collaborative RAG System

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com/GeoffreyWang1117/WiseNet/releases)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-green.svg)](https://fastapi.tiangolo.com/)
[![Ollama](https://img.shields.io/badge/Ollama-Integration-orange.svg)](https://ollama.ai/)

> **🚧 Current Version: 0.1.0 (Proof of Concept)**  
> A prototype demonstrating distributed collaborative RAG concepts with Ollama LLM and multimodal AI integration  
> **Author**: Geoffrey Wang (@GeoffreyWang1117)

**🌐 Live Demo**: [https://geoffreywang1117.github.io/WiseNet/](https://geoffreywang1117.github.io/WiseNet/)  
**📖 Documentation**: [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md)  
**Languages**: English | [中文](README_cn.md)

## 🌟 Project Overview

WiseNet is an innovative distributed collaborative Retrieval-Augmented Generation system designed to break down knowledge silos and establish intelligent knowledge-sharing networks across organizations. This version features advanced Ollama LLM integration and multimodal AI capabilities.

### ✨ Key Features (v0.1.0)

- **🤖 Hybrid Node System**: 8 specialized nodes including traditional knowledge bases and Ollama LLM integration
- **🖼️ Multimodal AI Support**: LLaVA integration for image analysis and creative generation
- **🚀 Intelligent Query Routing**: Automatic selection of optimal nodes based on query content
- **📊 Dynamic Reputation System**: Node quality scoring based on user feedback
- **⚡ Real-time Result Aggregation**: Smart ranking and deduplication of multi-node results
- **🎨 Intuitive Web Interface**: Clean, user-friendly query and management interface with multimodal support
- **🔧 One-Click Deployment**: Streamlined installation and startup process

### 🧠 Supported AI Models

**Traditional Knowledge Nodes:**
- General Knowledge Base (FAISS + Sentence Transformers)
- Technical Expert Node (specialized technical content)
- Academic Research Node (research-focused content)

**Ollama LLM Nodes:**
- **llama3**: Advanced general-purpose language model
- **gemma2**: Google's efficient language model  
- **llama3.2**: Latest Llama variant with enhanced capabilities
- **gemma3**: Next-generation Gemma model

**Multimodal AI Node:**
- **LLaVA (llava)**: Vision-Language model for image analysis and creative generation

## 🏗️ System Architecture (v0.1.0)

```
┌─────────────────────────────────────────────────────────────────────┐
│                        WiseNet 0.1 Architecture                    │
├─────────────────────────────────────────────────────────────────────┤
│  FastAPI Web Service (Port: 8000)                                  │
│  ┌────────────────┐ ┌────────────────┐ ┌────────────────┐          │
│  │ Knowledge Nodes│ │ Ollama LLM     │ │ Multimodal AI  │          │
│  │                │ │ Integration    │ │ (LLaVA)        │          │
│  │ •General KB    │ │ •llama3        │ │ •Image Analysis│          │
│  │ •Tech Expert   │ │ •gemma2        │ │ •Creative Gen  │          │
│  │ •Academic      │ │ •llama3.2      │ │ •Base64 Proc   │          │
│  │ •FAISS Index   │ │ •gemma3        │ │ •Multimodal    │          │
│  │ •Reputation    │ │ •HTTP API      │ │ •Web Interface │          │
│  └────────────────┘ └────────────────┘ └────────────────┘          │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              Enhanced Router & Feedback System             │   │
│  │  •Smart Node Selection  •Relevance Filtering              │   │
│  │  •Result Aggregation   •Dynamic Reputation Updates        │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

## 🛠️ Technology Stack

### Core Technologies
- **FastAPI**: High-performance async web framework
- **Ollama**: Local LLM inference server
- **Sentence Transformers**: Text embedding models
- **FAISS**: Vector similarity search
- **httpx**: Async HTTP client for Ollama integration
- **Python 3.8+**: Primary development language

### AI/ML Components
- **all-MiniLM-L6-v2**: Efficient embedding model
- **Ollama Models**: llama3, gemma2, llama3.2, gemma3, llava
- **LLaVA**: Vision-Language multimodal AI
- **Base64 Processing**: Image encoding/decoding
- **Async Concurrency**: Multi-node parallel querying

## 🚀 Quick Start

### 🐳 Method 1: Docker Deployment (Recommended)

```bash
# Clone the repository
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet

# One-click deployment with complete environment
./docker-deploy.sh compose

# Or deploy core service only
./docker-deploy.sh run
```

**Access URLs after deployment:**
- Main Interface: http://localhost:8000
- Multimodal Interface: http://localhost:8000/multimodal
- API Documentation: http://localhost:8000/docs

### 🛠️ Method 2: Local Installation

#### Prerequisites
1. **Ollama Installation** (Required)
   ```bash
   # Install Ollama first
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Pull required models
   ollama pull llama3
   ollama pull gemma2
   ollama pull llama3.2  
   ollama pull gemma3
   ollama pull llava
   ```

#### Local Installation Steps

```bash
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet

# Quick installation (auto-detects environment)
./quick_start.sh

# CPU-only version (if GPU issues)
./quick_start_cpu.sh
```

> **💡 Recommended: Use Docker deployment** - Includes complete dependency management and isolation

### 📋 Manual Installation Steps

1. **Clone Repository**
```bash
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet
```

2. **Create Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows
```

3. **Install Dependencies**
```bash
pip install -r requirements-simple.txt
```

4. **Start Ollama Service** (if not already running)
```bash
ollama serve
```

5. **Start CollectiveRAG Service**
```bash
python -m uvicorn app.main_simple:app --host 0.0.0.0 --port 8000 --reload
```

6. **Access Application**
- **Local**: http://localhost:8000
- **Multimodal Interface**: http://localhost:8000/multimodal
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 🌐 Remote Development Setup (VSCode + SSH)

### Method 1: VSCode Auto Port Forwarding (Recommended)
1. After starting the service, VSCode will auto-detect port 8000
2. Confirm forwarding in VSCode's "PORTS" panel at the bottom
3. If not auto-forwarded, manually add:
   - Open VSCode Command Palette (`Ctrl+Shift+P`)
   - Search "Forward a Port"
   - Enter port: `8000`
   - Select scope: "localhost"

### Method 2: Manual SSH Tunneling
```bash
# Execute on local Windows command line
ssh -L 8000:localhost:8000 username@your-workstation-ip

# Then access http://localhost:8000
```

## 🎮 Usage Examples

### 1. Standard Query Interface
1. Open browser and navigate to `http://localhost:8000`
2. Enter a query like: "Explain transformer architecture"
3. Observe how the system selects appropriate nodes (traditional KB + Ollama LLMs)
4. View aggregated results from multiple sources
5. Rate results to update node reputation

### 2. Multimodal AI Interface  
1. Navigate to `http://localhost:8000/multimodal`
2. **Image Analysis**: Upload an image and ask questions about it
3. **Creative Generation**: Request image creation with text prompts
4. **Mixed Mode**: Combine text and images for comprehensive analysis

### 3. API Examples
```python
import requests
import base64

# Standard text query
response = requests.post("http://localhost:8000/api/query", json={
    "query": "How to design distributed systems?",
    "max_results": 5
})

# Multimodal query with image
with open("image.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

response = requests.post("http://localhost:8000/api/multimodal-query", json={
    "query": "Analyze this image",
    "image_data": image_data,
    "mode": "analysis"
})
```

### 4. Demo Scenarios
- **Cross-domain queries**: "AI applications in healthcare"
- **Technical deep-dive**: "Transformer attention mechanism implementation"  
- **Academic research**: "How to write high-quality research papers"
- **Multimodal analysis**: Upload a chart image and ask for interpretation
- **Creative requests**: "Create an image of a futuristic city"

## 📊 Node Performance & Features

### Traditional Knowledge Nodes
- **General Knowledge**: Broad coverage, high reliability
- **Technical Expert**: Programming, system design, technical concepts
- **Academic Research**: Research methodologies, academic writing

### Ollama LLM Nodes
- **llama3**: Excellent for complex reasoning and detailed explanations
- **gemma2**: Fast responses, good for straightforward queries
- **llama3.2**: Enhanced capabilities, balanced performance
- **gemma3**: Latest improvements, optimized inference

### Multimodal AI Node (LLaVA)
- **Image Analysis**: Detailed description and interpretation
- **Creative Generation**: Text-to-image synthesis
- **Visual Q&A**: Answer questions about uploaded images
- **Mixed Media**: Combine text and visual information

## 🔧 Troubleshooting

### Common Issues & Solutions

#### 1. Ollama Connection Error
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama if not running
ollama serve

# Check if models are available
ollama list
```

#### 2. Model Not Found
```bash
# Pull missing models
ollama pull llama3
ollama pull gemma2
ollama pull llava
```

#### 3. PyTorch CUDA Installation Issues
```bash
# Use fixed startup script
./quick_start_fixed.sh

# Or fallback to CPU version
./quick_start_cpu.sh
```

#### 4. Multimodal Interface Issues
```bash
# Check LLaVA model availability
ollama pull llava

# Verify base64 image processing
curl -X POST "http://localhost:8000/api/multimodal-query" \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "image_data": "", "mode": "analysis"}'
```

#### 5. Performance Optimization
- **GPU Setup**: Ensure CUDA is properly configured for PyTorch
- **Memory Management**: Adjust batch sizes for available RAM
- **Concurrent Requests**: Limit parallel requests based on hardware

## 📈 Performance Optimization

### 🖥️ Hardware Utilization
- **AMD 5950X**: 32-core parallel processing for multi-node queries
- **128GB RAM**: Simultaneous loading of multiple embedding models and vector indices
- **Dual RTX 3090**: GPU-accelerated vector computation and LLM inference
- **CUDA 12.6**: Optimized GPU compute capability

### ⚡ Performance Features
- Async concurrent querying across all nodes
- Memory caching for frequent queries
- GPU-accelerated vector calculations
- Ollama model warm-up and persistence
- Relevance threshold filtering

## 📁 Project Structure

```
WiseNet/
├── app/
│   ├── core/
│   │   ├── simple_nodes.py        # Traditional knowledge nodes
│   │   └── ollama_integration.py  # Ollama LLM & multimodal nodes
│   ├── templates/
│   │   ├── index_fixed.html       # Main web interface  
│   │   └── multimodal.html        # Multimodal AI interface
│   └── main_simple.py             # FastAPI application
├── .vscode/                       # VSCode remote development config
├── docs/
│   ├── architecture.md            # Detailed architecture docs
│   └── roadmap-v0.1.md           # Version roadmap
├── requirements-simple.txt        # Core dependencies
├── requirements-simple-cpu.txt    # CPU-only dependencies  
├── quick_start_fixed.sh          # Recommended startup script
├── quick_start_cpu.sh            # CPU fallback script
└── README.md                     # This file
```

## 🔮 Roadmap

### v0.1.0 (Current) - Proof of Concept ✅
- ✅ Hybrid node system (Traditional + Ollama LLMs)
- ✅ Multimodal AI integration (LLaVA)  
- ✅ Intelligent query routing
- ✅ Dynamic reputation system
- ✅ Comprehensive web interfaces
- ✅ One-click deployment

### v0.2.0 (Planned) - True Distribution 🔄
- 🔄 Cross-network node communication
- 🔄 Automatic node discovery
- 🔄 Load balancing
- 🔄 Fault tolerance
- 🔄 Extended Ollama model support

### v1.0.0 (Future) - Production Ready 🎯
- 🎯 Enterprise-grade security
- 🎯 Large-scale deployment
- 🎯 Federated learning
- 🎯 Commercial features
- 🎯 Advanced multimodal capabilities

## 🤝 Contributing

We welcome community contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### 🎯 Open Tasks
- [ ] Additional Ollama model integrations
- [ ] Enhanced multimodal capabilities
- [ ] GPU-accelerated vector computation
- [ ] Advanced reputation algorithms
- [ ] Query history analytics
- [ ] Node performance monitoring

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

Special thanks to:
- [Ollama](https://ollama.ai/) for excellent local LLM inference
- [LLaVA](https://llava-vl.github.io/) for multimodal AI capabilities
- Sentence Transformers project
- FAISS vector search library
- FastAPI framework

---

**🌟 Star this project if it's helpful!**

If WiseNet helps with your research or project, please consider giving us a ⭐ star - it means a lot to us!

**🚧 Note**: This is version 0.1.0 proof of concept, showcasing integration with Ollama LLMs and multimodal AI. Please wait for future versions for production use.
