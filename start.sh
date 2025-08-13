#!/bin/bash

echo "🚀 WiseNet v0.1 启动脚本"
echo "========================"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到Python3，请先安装Python"
    exit 1
fi

echo "✅ Python: $(python3 --version)"

# 创建/激活虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv || { echo "❌ 虚拟环境创建失败"; exit 1; }
fi

echo "📦 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📚 安装依赖包..."
pip install --upgrade pip
pip install -r requirements.txt || { echo "❌ 依赖安装失败，尝试使用简化依赖"; pip install -r requirements-simple.txt; }

# 启动服务
echo "🚀 启动WiseNet服务器..."
echo "访问地址: http://localhost:8000"
echo "按Ctrl+C停止服务"
echo ""
uvicorn app.main_simple:app --host 0.0.0.0 --port 8000 --reload
