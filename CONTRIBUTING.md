# WiseNet (CollectiveRAG) 贡献指南

感谢您对 WiseNet (CollectiveRAG) 项目的兴趣！我们欢迎社区的贡献。

## 🚀 如何开始贡献

### 1. Fork 项目
在 GitHub 上 Fork 这个项目到您的账户。

### 2. 克隆项目
```bash
git clone https://github.com/GeoffreyWang1117/WiseNet.git
cd WiseNet
```

### 3. 创建开发分支
```bash
git checkout -b feature/your-feature-name
```

### 4. 设置开发环境
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 复制环境配置
cp .env.example .env
```

### 5. 运行测试
```bash
pytest tests/
```

## 📝 代码规范

### Python 代码规范
- 遵循 PEP 8 标准
- 使用 Black 进行代码格式化
- 使用 isort 进行导入排序
- 使用 flake8 进行代码检查
- 使用 mypy 进行类型检查

```bash
# 格式化代码
black app/
isort app/

# 检查代码
flake8 app/
mypy app/
```

### 提交规范
使用约定式提交（Conventional Commits）：

```
type(scope): description

[optional body]

[optional footer(s)]
```

类型：
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更改
- `style`: 代码格式更改
- `refactor`: 重构
- `test`: 添加或修改测试
- `chore`: 构建过程或辅助工具的变动

示例：
```
feat(api): add node reputation ranking endpoint

Add a new endpoint to get reputation rankings for knowledge nodes.
This enables better node selection in the collective router.

Closes #123
```

## 🧪 测试指南

### 运行测试
```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_collective_router.py

# 运行覆盖率测试
pytest --cov=app tests/
```

### 编写测试
- 为新功能编写单元测试
- 为 API 端点编写集成测试
- 保持测试覆盖率在 80% 以上

## 🔄 提交 PR

### 1. 确保代码质量
```bash
# 运行所有检查
black app/ tests/
isort app/ tests/
flake8 app/ tests/
mypy app/
pytest
```

### 2. 提交更改
```bash
git add .
git commit -m "feat: your feature description"
git push origin feature/your-feature-name
```

### 3. 创建 Pull Request
- 在 GitHub 上创建 PR
- 填写详细的 PR 描述
- 链接相关的 issue
- 请求代码审查

### PR 模板
```markdown
## 📝 描述
简要描述此 PR 的更改。

## 🔗 相关 Issue
Fixes #(issue number)

## 📋 更改类型
- [ ] Bug 修复
- [ ] 新功能
- [ ] 重构
- [ ] 文档更新
- [ ] 测试添加/更新

## ✅ 检查清单
- [ ] 代码遵循项目规范
- [ ] 已添加必要的测试
- [ ] 所有测试通过
- [ ] 已更新相关文档
- [ ] PR 标题遵循约定式提交规范

## 🧪 测试
描述如何测试这些更改。

## 📸 截图（如适用）
添加截图来帮助解释你的更改。
```

## 📋 开发任务

### 高优先级任务
- [ ] 完善分布式路由算法
- [ ] 实现节点自动发现机制
- [ ] 添加实时监控面板
- [ ] 优化向量检索性能

### 中优先级任务
- [ ] 添加更多嵌入模型支持
- [ ] 实现联邦学习功能
- [ ] 完善API文档
- [ ] 添加性能基准测试

### 低优先级任务
- [ ] 实现Web界面
- [ ] 添加多语言支持
- [ ] 集成更多向量数据库
- [ ] 添加图形化监控

## 🐛 报告 Bug

使用 GitHub Issues 报告 bug，包含：
1. 详细的重现步骤
2. 期望行为和实际行为
3. 运行环境信息
4. 相关日志和错误信息

## 💡 功能建议

使用 GitHub Issues 提交功能建议，包含：
1. 功能的详细描述
2. 使用场景和动机
3. 可能的实现方案
4. 任何相关的参考资料

## 📞 获取帮助

- GitHub Discussions: 用于讨论和问答
- GitHub Issues: 用于 bug 报告和功能请求
- 邮件: wisenet@example.com

## 📜 许可证

通过贡献到本项目，您同意您的贡献将在 MIT 许可证下许可。

---

感谢您的贡献！🎉
