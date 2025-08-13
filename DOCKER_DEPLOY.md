# WiseNet (CollectiveRAG) Docker 部署指南

## 🐳 快速开始

### 方法1: 一键Docker部署 (推荐)

```bash
# 克隆项目
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet

# 构建并启动完整环境（包含Ollama）
./docker-deploy.sh compose

# 或者仅启动核心服务
./docker-deploy.sh run
```

### 方法2: 手动Docker命令

```bash
# 构建镜像
docker build -t wisenet:0.1.0 .

# 运行容器
docker run -d \
  --name wisenet-app \
  -p 8000:8000 \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/data:/app/data \
  wisenet:0.1.0
```

## 📋 部署选项

### 🏃‍♂️ 快速部署模式
- 仅包含WiseNet核心服务
- 最小化依赖，快速启动
- 适合演示和测试

```bash
./docker-deploy.sh run
```

### 🚀 完整部署模式
- 包含WiseNet + Ollama LLM服务
- 支持本地大语言模型
- 适合生产环境

```bash
./docker-deploy.sh compose
```

## 🛠️ 管理命令

```bash
# 构建镜像
./docker-deploy.sh build

# 启动服务
./docker-deploy.sh compose

# 停止服务  
./docker-deploy.sh stop

# 查看日志
./docker-deploy.sh logs

# 清理环境
./docker-deploy.sh clean
```

## 🌐 访问地址

启动后可通过以下地址访问：

- **主界面**: http://localhost:8000
- **多模态界面**: http://localhost:8000/multimodal  
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## 📊 资源要求

### 最小配置
- CPU: 2核心
- 内存: 4GB RAM
- 存储: 10GB

### 推荐配置  
- CPU: 4核心
- 内存: 8GB RAM
- 存储: 20GB
- GPU: 可选，用于加速AI推理

## 🔧 环境变量配置

可通过环境变量自定义配置：

```bash
# 设置环境
export ENVIRONMENT=production

# 设置日志级别
export LOG_LEVEL=info

# 启动容器
docker run -d \
  --name wisenet-app \
  -p 8000:8000 \
  -e ENVIRONMENT=production \
  -e LOG_LEVEL=info \
  wisenet:0.1.0
```

## 🐛 故障排除

### 常见问题

1. **端口占用**
   ```bash
   # 检查端口占用
   lsof -i :8000
   
   # 使用其他端口
   docker run -p 8080:8000 wisenet:0.1.0
   ```

2. **权限问题**
   ```bash
   # 给脚本添加执行权限
   chmod +x docker-deploy.sh
   ```

3. **镜像构建失败**
   ```bash
   # 清理Docker缓存
   docker system prune -a
   
   # 重新构建
   ./docker-deploy.sh build
   ```

### 查看日志
```bash
# 容器日志
docker logs wisenet-app

# 实时日志
docker logs -f wisenet-app

# Docker Compose日志  
docker compose -f docker-compose.simple.yml logs -f
```

## 🔄 更新部署

```bash
# 停止现有服务
./docker-deploy.sh stop

# 拉取最新代码
git pull

# 重新构建和部署
./docker-deploy.sh compose
```

## 🌟 生产环境建议

1. **使用外部数据库**: 配置PostgreSQL或MySQL
2. **配置反向代理**: 使用Nginx或Traefik
3. **启用HTTPS**: 配置SSL证书
4. **监控日志**: 使用ELK stack或类似工具
5. **备份数据**: 定期备份重要数据

## 📞 支持

如遇问题，请：
1. 查看日志文件
2. 检查[常见问题](https://github.com/GeoffreyWang1117/WiseNet/issues)
3. 提交[Issue](https://github.com/GeoffreyWang1117/WiseNet/issues/new)

---

*WiseNet (CollectiveRAG) v0.1.0 - 分布式协作检索增强生成系统*
