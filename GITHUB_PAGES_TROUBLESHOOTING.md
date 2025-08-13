# GitHub Pages 部署故障排除指南

## 🚨 常见部署失败原因

### 1. **仓库设置问题**
**问题**: GitHub Pages没有正确配置
**解决方案**:
1. 进入GitHub仓库 → Settings → Pages
2. Source选择 "GitHub Actions" 
3. 确保不是 "Deploy from a branch"

### 2. **权限问题** 
**问题**: Actions没有部署权限
**解决方案**:
1. 进入GitHub仓库 → Settings → Actions → General
2. 滚动到 "Workflow permissions"
3. 选择 "Read and write permissions"
4. 勾选 "Allow GitHub Actions to create and approve pull requests"

### 3. **Workflow配置错误**
**问题**: `.github/workflows/pages.yml` 配置不正确
**当前修复**:
- ✅ 简化为静态内容部署
- ✅ 添加 `.nojekyll` 防止Jekyll处理
- ✅ 正确的权限配置
- ✅ 添加手动触发选项

### 4. **文件路径问题**
**问题**: 找不到要部署的文件
**检查**: 确保 `docs/demo/index.html` 存在且有效

### 5. **首次部署延迟**
**问题**: 首次启用Pages可能需要时间
**解决方案**: 等待5-10分钟后再检查

## 🔧 修复后的配置

### Workflow 特点:
```yaml
name: Deploy static content to Pages
on:
  push:
    branches: ["main"]
  workflow_dispatch:  # 允许手动触发

permissions:
  contents: read
  pages: write        # Pages写入权限
  id-token: write     # OIDC token权限
```

### 部署路径:
- 源目录: `./docs/demo`
- 包含文件: `index.html`, `README.md`, `.nojekyll`

## 📊 部署状态检查

### 1. GitHub Actions
访问: `https://github.com/GeoffreyWang1117/WiseNet/actions`
- 查看最新的workflow运行状态
- 检查是否有错误日志

### 2. Pages 设置
访问: `https://github.com/GeoffreyWang1117/WiseNet/settings/pages`
- 确认Source设为 "GitHub Actions"
- 查看部署历史

### 3. 访问测试
预期URL: `https://geoffreywang1117.github.io/WiseNet/`
- 如果404: 检查文件路径和权限
- 如果500: 检查HTML语法

## 🚀 手动触发部署

如果自动部署失败，可以手动触发:
1. 进入 GitHub仓库 → Actions
2. 选择 "Deploy static content to Pages"
3. 点击 "Run workflow" → "Run workflow"

## 📝 当前状态 (已修复)

✅ **Workflow配置**: 已优化为静态部署  
✅ **权限设置**: 已添加正确的permissions  
✅ **Jekyll禁用**: 已添加.nojekyll文件  
✅ **手动触发**: 已添加workflow_dispatch  
✅ **代码推送**: 已触发新的部署  

## 🔍 调试命令

本地验证文件结构:
```bash
# 检查演示文件
ls -la docs/demo/

# 验证HTML语法 (如果有工具)
html5validator docs/demo/index.html

# 测试本地服务器
cd docs/demo && python -m http.server 8080
```

## 📞 如果仍有问题

1. **检查Actions日志**: 点击失败的workflow查看详细错误
2. **验证权限**: 确保仓库owner有正确的权限设置
3. **等待生效**: GitHub Pages更新可能需要几分钟
4. **清除缓存**: 强制刷新浏览器缓存 (Ctrl+F5)

---
*最后更新: 2025-08-13 - 修复workflow配置并重新部署*
