#!/bin/bash

# Step-Audio2 一键启动脚本
# 自动选择最空闲的 GPU 并启动 Docker 容器

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印函数
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_banner() {
    echo ""
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║          Step-Audio2 Docker Startup Script               ║"
    echo "║          GPU 智能管理 + 多模式支持                        ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
}

# 检查依赖
check_dependencies() {
    print_info "检查系统依赖..."

    # 检查 Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    print_success "Docker 已安装"

    # 检查 nvidia-docker
    if ! docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi &> /dev/null; then
        print_error "nvidia-docker 未正确配置"
        print_info "请安装 NVIDIA Container Toolkit:"
        print_info "  https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html"
        exit 1
    fi
    print_success "nvidia-docker 已配置"

    # 检查 nvidia-smi
    if ! command -v nvidia-smi &> /dev/null; then
        print_error "nvidia-smi 未找到，请安装 NVIDIA 驱动"
        exit 1
    fi
    print_success "NVIDIA 驱动已安装"
}

# 自动选择最空闲的 GPU
select_gpu() {
    print_info "扫描 GPU 使用情况..."

    # 获取所有 GPU 的显存使用情况
    GPU_INFO=$(nvidia-smi --query-gpu=index,memory.used,memory.total,name --format=csv,noheader,nounits)

    if [ -z "$GPU_INFO" ]; then
        print_error "未检测到可用的 GPU"
        exit 1
    fi

    echo ""
    echo "可用 GPU 列表:"
    echo "----------------------------------------"
    echo "$GPU_INFO" | awk -F', ' '{printf "GPU %s: %s - %.1f%% 已使用 (%d/%d MB)\n", $1, $4, ($2/$3)*100, $2, $3}'
    echo "----------------------------------------"

    # 选择显存使用最少的 GPU
    GPU_ID=$(echo "$GPU_INFO" | sort -t',' -k2 -n | head -1 | cut -d',' -f1)

    if [ -z "$GPU_ID" ]; then
        print_error "无法选择 GPU"
        exit 1
    fi

    print_success "已选择 GPU $GPU_ID (显存占用最少)"
    echo ""

    export NVIDIA_VISIBLE_DEVICES=$GPU_ID
}

# 检查模型文件
check_model() {
    print_info "检查模型文件..."

    if [ ! -d "./Step-Audio-2-mini" ]; then
        print_warning "模型目录 ./Step-Audio-2-mini 不存在"
        print_info "请先下载模型:"
        print_info "  git lfs install"
        print_info "  git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini"
        exit 1
    fi

    print_success "模型文件已就绪"
}

# 加载环境变量
load_env() {
    if [ ! -f ".env" ]; then
        print_warning ".env 文件不存在，使用默认配置"
        if [ -f ".env.example" ]; then
            print_info "复制 .env.example 到 .env..."
            cp .env.example .env
        fi
    else
        print_info "加载环境变量..."
        source .env
    fi
}

# 创建必要的目录
create_directories() {
    print_info "创建必要的目录..."
    mkdir -p output logs /tmp/stepaudio2
    print_success "目录创建完成"
}

# 启动容器
start_container() {
    local MODE=${1:-api}

    print_info "启动模式: $MODE"

    # 设置模式
    export MODE=$MODE

    # 停止已有容器
    if docker ps -a | grep -q stepaudio2; then
        print_info "停止已有容器..."
        docker-compose down
    fi

    # 构建镜像（如果需要）
    if ! docker images | grep -q stepaudio2; then
        print_info "首次运行，构建 Docker 镜像..."
        print_warning "这可能需要 10-20 分钟，请耐心等待..."
        docker-compose build
    fi

    # 启动容器
    print_info "启动容器..."
    docker-compose up -d

    # 等待容器启动
    print_info "等待服务启动..."
    sleep 5

    # 检查容器状态
    if docker ps | grep -q stepaudio2; then
        print_success "容器启动成功！"
        echo ""
        show_access_info
    else
        print_error "容器启动失败"
        print_info "查看日志:"
        print_info "  docker-compose logs"
        exit 1
    fi
}

# 显示访问信息
show_access_info() {
    local PORT=${PORT:-8000}
    local UI_PORT=${UI_PORT:-7862}
    local MCP_PORT=${MCP_PORT:-8001}
    local MODE=${MODE:-api}

    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║                    访问信息                                ║"
    echo "╠════════════════════════════════════════════════════════════╣"

    case $MODE in
        ui)
            echo "║  模式: UI 界面                                            ║"
            echo "║  访问地址: http://0.0.0.0:$UI_PORT                          ║"
            ;;
        api)
            echo "║  模式: API 服务                                           ║"
            echo "║  API 地址: http://0.0.0.0:$PORT                            ║"
            echo "║  Swagger 文档: http://0.0.0.0:$PORT/docs                   ║"
            echo "║  健康检查: http://0.0.0.0:$PORT/health                     ║"
            ;;
        mcp)
            echo "║  模式: MCP 服务                                           ║"
            echo "║  MCP 端口: $MCP_PORT                                       ║"
            ;;
    esac

    echo "║                                                            ║"
    echo "║  GPU: $NVIDIA_VISIBLE_DEVICES                                             ║"
    echo "║  GPU 空闲超时: ${GPU_IDLE_TIMEOUT:-600} 秒                        ║"
    echo "╠════════════════════════════════════════════════════════════╣"
    echo "║  常用命令:                                                 ║"
    echo "║  - 查看日志: docker-compose logs -f                        ║"
    echo "║  - 停止服务: docker-compose down                           ║"
    echo "║  - 重启服务: docker-compose restart                        ║"
    echo "║  - 查看状态: docker ps                                     ║"
    echo "║  - GPU 监控: nvidia-smi                                    ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
}

# 显示使用帮助
show_help() {
    echo "用法: $0 [模式]"
    echo ""
    echo "模式选项:"
    echo "  ui     - 启动 Gradio Web 界面"
    echo "  api    - 启动 RESTful API 服务 (默认)"
    echo "  mcp    - 启动 FastMCP 工具服务"
    echo ""
    echo "示例:"
    echo "  $0         # 启动 API 服务（默认）"
    echo "  $0 ui      # 启动 UI 界面"
    echo "  $0 mcp     # 启动 MCP 服务"
    echo ""
    exit 0
}

# 主函数
main() {
    # 显示横幅
    print_banner

    # 解析参数
    if [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
        show_help
    fi

    local MODE=${1:-api}

    # 验证模式
    if [[ ! "$MODE" =~ ^(ui|api|mcp)$ ]]; then
        print_error "无效的模式: $MODE"
        show_help
    fi

    # 执行检查和启动
    check_dependencies
    select_gpu
    check_model
    load_env
    create_directories
    start_container $MODE
}

# 执行主函数
main "$@"
