#!/bin/bash

echo "🚀 WiseNet GitHub Pages 发布脚本"
echo "================================"

# 检查git状态
if [ ! -d ".git" ]; then
    echo "❌ 不是Git仓库，请先初始化Git"
    exit 1
fi

# 检查是否有未提交的更改
if [ -n "$(git status --porcelain)" ]; then
    echo "📝 检测到未提交的更改，正在提交..."
    git add .
    read -p "提交信息 (默认: 'Update WiseNet demo'): " commit_msg
    commit_msg=${commit_msg:-"Update WiseNet demo"}
    git commit -m "$commit_msg"
fi

# 推送到GitHub
echo "⬆️ 推送到GitHub..."
git push origin main

echo "✅ 发布完成！"
echo ""
echo "📄 系统文档: ./SYSTEM_OVERVIEW.md"
echo "🌐 Demo页面将在几分钟内更新: https://geoffreywang1117.github.io/WiseNet/"
echo "📱 移动端友好，响应式设计"
echo ""
echo "💡 GitHub Pages 设置提醒："
echo "   1. 进入 GitHub 仓库 Settings > Pages"
echo "   2. Source 选择 'GitHub Actions'"
echo "   3. 等待部署完成"
