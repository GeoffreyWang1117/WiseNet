# WiseNet 项目部署指南

## 🚀 项目重命名完成

### 📋 变更总结

**项目信息**
- **原名称**: CollectiveRAG  
- **新名称**: WiseNet  
- **作者**: Geoffrey Wang (@GeoffreyWang1117)  
- **GitHub**: https://github.com/GeoffreyWang1117/WiseNet  

**主要改进**
- ✅ 移除硬编码路径，支持环境变量配置
- ✅ 更新项目名称和作者信息
- ✅ 优化部署配置
- ✅ 双语文档完善

## 🔧 环境变量配置

在部署时，可以通过环境变量覆盖默认配置：

```bash
# WiseNet服务配置
export WISENET_BASE_URL="http://localhost:8000"

# Ollama配置（如果不在本地）  
export OLLAMA_BASE_URL="http://your-ollama-server:11434"

# 数据库配置
export DATABASE_URL="postgresql://user:password@your-db-host:5432/wisenet"
export REDIS_URL="redis://your-redis-host:6379"
```

## 📁 文件夹重命名

建议在GitHub上创建新仓库时，将文件夹从 `CollectiveRAG` 重命名为 `WiseNet`：

```bash
# 在本地重命名文件夹
cd /path/to/your/projects/
mv CollectiveRAG WiseNet
cd WiseNet

# 更新git远程仓库
git remote set-url origin https://github.com/GeoffreyWang1117/WiseNet.git
```

## 🚀 一键部署命令

更新后的部署命令：

```bash
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet
./quick_start_fixed.sh
```

## 📊 项目架构更新

系统名称已更新为 **WiseNet**，所有相关配置文件都已同步更新。

## 🌟 为什么选择 WiseNet

1. **简短易记**: 只有7个字母，容易拼写和记忆
2. **含义明确**: "Wise"(智慧) + "Net"(网络) = 智慧网络
3. **国际化**: 英文名称便于国际传播
4. **技术感**: 体现了智能网络的特性
5. **品牌友好**: 简洁现代，符合当代命名趋势

## 📄 迁移检查清单

- [x] README.md 双语文档更新
- [x] 应用配置文件更新 (config.py)  
- [x] FastAPI应用标题更新
- [x] Docker配置更新
- [x] 环境变量示例更新
- [x] 演示脚本更新
- [x] 数据库名称更新
- [x] GitHub链接更新

所有硬编码问题已解决，项目现在支持灵活的环境配置！
