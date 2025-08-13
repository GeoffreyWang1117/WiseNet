FROM python:3.11-slim

# 设置标签信息
LABEL maintainer="Geoffrey Wang <GeoffreyWang1117>" \
      version="0.1.0" \
      description="WiseNet (CollectiveRAG) - Distributed Collaborative RAG System"

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt requirements-simple.txt ./

# 安装Python依赖（使用simple版本以减少镜像大小）
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements-simple.txt

# 复制应用代码
COPY app/ ./app/
COPY *.py ./

# 创建必要的目录
RUN mkdir -p logs data

# 创建非root用户
RUN useradd --create-home --shell /bin/bash wisenet \
    && chown -R wisenet:wisenet /app
USER wisenet

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main_simple:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
