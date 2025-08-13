# WiseNet (CollectiveRAG) 外部API集成使用指南

## 🌟 功能概述

WiseNet v0.1.0 现已支持集成多个外部大模型服务商的API，包括：

- **OpenAI** (GPT-4, GPT-3.5-turbo)
- **Anthropic** (Claude 3系列)
- **Google** (Gemini Pro)
- **DeepSeek** (DeepSeek-Chat, DeepSeek-Coder)
- **智谱AI** (GLM-4, GLM-4V, GLM-3-turbo)

## 🔒 安全特性

- **加密存储**: 使用AES-256对称加密算法安全存储API密钥
- **密钥派生**: 基于系统特征和PBKDF2算法派生加密密钥
- **本地存储**: API密钥仅存储在本地，不会上传到任何外部服务器

## 📋 安装依赖

首先确保安装了加密库依赖：

```bash
# 方式1: 完整安装
pip install -r requirements.txt

# 方式2: 仅安装加密库
pip install cryptography>=41.0.0
```

## 🚀 使用方法

### 1. 启动服务

```bash
# 使用快速启动脚本
./quick_start.sh

# 或手动启动
uvicorn app.main_simple:app --host 0.0.0.0 --port 8000 --reload
```

### 2. 配置API密钥

访问配置管理页面：http://localhost:8000/api-config

或通过API接口配置：

```bash
# 保存API密钥
curl -X POST "http://localhost:8000/api/keys/save" \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "openai",
    "api_key": "your-openai-api-key-here"
  }'

# 测试连接
curl -X POST "http://localhost:8000/api/keys/test" \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "openai",
    "model": "gpt-3.5-turbo"
  }'
```

### 3. 使用外部API进行查询

配置完成后，外部API节点会自动加入到WiseNet集群中。您可以：

1. **通过Web界面查询**: 访问 http://localhost:8000
2. **通过API查询**: 
   ```bash
   curl -X POST "http://localhost:8000/api/query" \
     -H "Content-Type: application/json" \
     -d '{
       "query": "解释一下什么是Transformer架构",
       "max_results": 10
     }'
   ```

## 🔧 API服务商配置指南

### OpenAI
- **获取API密钥**: https://platform.openai.com/api-keys
- **支持模型**: gpt-4, gpt-4-turbo, gpt-3.5-turbo
- **密钥格式**: `sk-...` 

### Anthropic Claude
- **获取API密钥**: https://console.anthropic.com/
- **支持模型**: claude-3-opus, claude-3-sonnet, claude-3-haiku
- **密钥格式**: `sk-ant-...`

### Google Gemini
- **获取API密钥**: https://ai.google.dev/
- **支持模型**: gemini-pro, gemini-pro-vision
- **密钥格式**: `AI...`

### DeepSeek
- **获取API密钥**: https://platform.deepseek.com/
- **支持模型**: deepseek-chat, deepseek-coder
- **密钥格式**: `sk-...`

### 智谱AI
- **获取API密钥**: https://open.bigmodel.cn/
- **支持模型**: glm-4, glm-4v, glm-3-turbo
- **密钥格式**: API Key

## 🛠️ 管理命令

### 查看配置状态
```bash
curl http://localhost:8000/api/keys/status
```

### 查看可用服务商
```bash
curl http://localhost:8000/api/keys/providers
```

### 删除API密钥
```bash
curl -X DELETE http://localhost:8000/api/keys/openai
```

## 📊 工作原理

1. **自动检测**: 系统启动时自动检测已配置的API服务商
2. **节点创建**: 为每个配置的服务商/模型组合创建外部API节点
3. **智能路由**: 查询时系统会同时调用本地节点和外部API节点
4. **结果融合**: 根据相关性和信誉度对所有结果进行排序和融合
5. **反馈学习**: 用户反馈会影响外部API节点的信誉评分

## 🔍 结果示例

当您查询一个问题时，系统可能返回如下结果：

```json
{
  "query": "什么是Transformer架构",
  "results": [
    {
      "title": "OpenAI GPT-4 回复",
      "content": "Transformer是一种深度学习架构...",
      "provider": "openai",
      "model": "gpt-4",
      "similarity_score": 0.95,
      "source_node_name": "OPENAI gpt-4"
    },
    {
      "title": "本地知识库匹配",
      "content": "Transformer架构介绍...",
      "similarity_score": 0.87,
      "source_node_name": "技术专家"
    }
  ]
}
```

## ⚠️ 注意事项

1. **费用控制**: 外部API调用会产生费用，请合理使用
2. **速率限制**: 不同服务商有不同的API调用限制
3. **数据隐私**: 查询内容会发送到外部服务商，请注意隐私
4. **网络依赖**: 外部API需要稳定的网络连接

## 🐛 故障排除

### API密钥无法保存
- 检查cryptography库是否正确安装
- 确保有足够的磁盘空间创建data目录

### 外部API调用失败
- 验证API密钥是否正确
- 检查网络连接和防火墙设置
- 确认API服务商账户余额充足

### 节点未显示在状态中
- 重启服务后检查日志
- 确认API密钥配置成功
- 检查服务商是否支持选定的模型

## 🔄 升级和维护

定期检查：
- API密钥是否过期
- 服务商是否更新了API规范
- WiseNet是否有新版本可用

---

💡 **提示**: 建议先配置一个免费或低成本的API服务商进行测试，熟悉功能后再添加其他服务商。

🎯 **最佳实践**: 结合本地知识库和外部API，可以获得最全面和准确的回答。
