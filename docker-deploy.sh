#!/bin/bash

# WiseNet (CollectiveRAG) Docker 构建和部署脚本 v0.1.0
# 作者: Geoffrey Wang (@GeoffreyWang1117)

set -e

echo "🐳 WiseNet (CollectiveRAG) Docker 构建和部署脚本 v0.1.0"
echo "================================================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 版本信息
VERSION="0.1.0"
IMAGE_NAME="wisenet"
CONTAINER_NAME="wisenet-app"

# 函数：打印彩色消息
print_message() {
    echo -e "${2}$1${NC}"
}

# 函数：检查Docker是否安装
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_message "❌ Docker 未安装，请先安装 Docker" $RED
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_message "⚠️  docker-compose 未安装，将使用 docker compose" $YELLOW
    fi
    
    print_message "✅ Docker 环境检查通过" $GREEN
}

# 函数：构建Docker镜像
build_image() {
    print_message "🔨 开始构建 WiseNet Docker 镜像..." $BLUE
    
    docker build -t ${IMAGE_NAME}:${VERSION} -t ${IMAGE_NAME}:latest . || {
        print_message "❌ Docker 镜像构建失败" $RED
        exit 1
    }
    
    print_message "✅ Docker 镜像构建完成" $GREEN
    
    # 显示镜像信息
    echo ""
    print_message "📊 镜像信息:" $BLUE
    docker images ${IMAGE_NAME}
}

# 函数：运行容器
run_container() {
    print_message "🚀 启动 WiseNet 容器..." $BLUE
    
    # 停止并删除现有容器（如果存在）
    if docker ps -a | grep -q ${CONTAINER_NAME}; then
        print_message "🛑 停止现有容器..." $YELLOW
        docker stop ${CONTAINER_NAME} >/dev/null 2>&1 || true
        docker rm ${CONTAINER_NAME} >/dev/null 2>&1 || true
    fi
    
    # 创建必要的目录
    mkdir -p logs data
    
    # 启动容器
    docker run -d \
        --name ${CONTAINER_NAME} \
        -p 8000:8000 \
        -v "$(pwd)/logs:/app/logs" \
        -v "$(pwd)/data:/app/data" \
        --restart unless-stopped \
        ${IMAGE_NAME}:${VERSION} || {
        print_message "❌ 容器启动失败" $RED
        exit 1
    }
    
    print_message "✅ 容器启动成功" $GREEN
    
    # 等待服务启动
    print_message "⏳ 等待服务启动..." $YELLOW
    sleep 10
    
    # 检查容器状态
    if docker ps | grep -q ${CONTAINER_NAME}; then
        print_message "✅ WiseNet 服务运行正常" $GREEN
        echo ""
        print_message "🌐 访问地址:" $BLUE
        echo "   • 主界面: http://localhost:8000"
        echo "   • 多模态: http://localhost:8000/multimodal"
        echo "   • API文档: http://localhost:8000/docs"
        echo ""
    else
        print_message "❌ 容器启动失败，请检查日志" $RED
        docker logs ${CONTAINER_NAME}
        exit 1
    fi
}

# 函数：使用docker-compose启动
run_compose() {
    print_message "🐳 使用 Docker Compose 启动完整环境..." $BLUE
    
    if [ -f "docker-compose.simple.yml" ]; then
        docker compose -f docker-compose.simple.yml down 2>/dev/null || true
        docker compose -f docker-compose.simple.yml up -d || {
            print_message "❌ Docker Compose 启动失败" $RED
            exit 1
        }
        
        print_message "✅ Docker Compose 环境启动成功" $GREEN
        echo ""
        print_message "🌐 服务访问地址:" $BLUE
        echo "   • WiseNet 主界面: http://localhost:8000"
        echo "   • Ollama API: http://localhost:11434"
        echo ""
        
        print_message "📋 管理命令:" $YELLOW
        echo "   • 查看日志: docker compose -f docker-compose.simple.yml logs -f"
        echo "   • 停止服务: docker compose -f docker-compose.simple.yml down"
        echo ""
    else
        print_message "❌ docker-compose.simple.yml 文件不存在" $RED
        exit 1
    fi
}

# 函数：显示帮助
show_help() {
    echo "WiseNet (CollectiveRAG) Docker 部署脚本"
    echo ""
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  build     构建 Docker 镜像"
    echo "  run       运行单个容器"
    echo "  compose   使用 Docker Compose 启动完整环境"
    echo "  stop      停止所有容器"
    echo "  clean     清理镜像和容器"
    echo "  logs      查看容器日志"
    echo "  help      显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 build && $0 compose    # 构建并启动完整环境"
    echo "  $0 run                    # 仅运行 WiseNet 核心服务"
    echo ""
}

# 函数：停止服务
stop_services() {
    print_message "🛑 停止 WiseNet 服务..." $YELLOW
    
    # 停止 docker-compose 服务
    if [ -f "docker-compose.simple.yml" ]; then
        docker compose -f docker-compose.simple.yml down 2>/dev/null || true
    fi
    
    # 停止单个容器
    docker stop ${CONTAINER_NAME} 2>/dev/null || true
    docker rm ${CONTAINER_NAME} 2>/dev/null || true
    
    print_message "✅ 服务已停止" $GREEN
}

# 函数：清理
clean_up() {
    print_message "🧹 清理 Docker 资源..." $YELLOW
    
    stop_services
    
    # 删除镜像
    docker rmi ${IMAGE_NAME}:${VERSION} ${IMAGE_NAME}:latest 2>/dev/null || true
    
    # 清理未使用的资源
    docker system prune -f
    
    print_message "✅ 清理完成" $GREEN
}

# 函数：查看日志
show_logs() {
    if docker ps | grep -q ${CONTAINER_NAME}; then
        print_message "📋 WiseNet 容器日志:" $BLUE
        docker logs -f ${CONTAINER_NAME}
    elif [ -f "docker-compose.simple.yml" ]; then
        print_message "📋 Docker Compose 服务日志:" $BLUE
        docker compose -f docker-compose.simple.yml logs -f
    else
        print_message "❌ 没有运行的容器" $RED
    fi
}

# 主程序
main() {
    case "${1:-help}" in
        "build")
            check_docker
            build_image
            ;;
        "run")
            check_docker
            build_image
            run_container
            ;;
        "compose")
            check_docker
            build_image
            run_compose
            ;;
        "stop")
            stop_services
            ;;
        "clean")
            clean_up
            ;;
        "logs")
            show_logs
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# 检查是否在项目根目录
if [ ! -f "app/main_simple.py" ]; then
    print_message "❌ 请在 WiseNet 项目根目录运行此脚本" $RED
    exit 1
fi

main "$@"
