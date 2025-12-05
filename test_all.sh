#!/bin/bash

# Step-Audio2 完整测试脚本
# 验证 Docker 化、GPU 管理、UI、API、MCP 所有功能

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_test() {
    echo -e "${BLUE}[TEST]${NC} $1"
}

print_pass() {
    echo -e "${GREEN}[PASS]${NC} $1"
}

print_fail() {
    echo -e "${RED}[FAIL]${NC} $1"
}

print_section() {
    echo ""
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║  $1"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
}

# 测试计数
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

run_test() {
    local test_name="$1"
    local test_command="$2"
    
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    print_test "$test_name"
    
    if eval "$test_command" > /dev/null 2>&1; then
        print_pass "$test_name"
        PASSED_TESTS=$((PASSED_TESTS + 1))
        return 0
    else
        print_fail "$test_name"
        FAILED_TESTS=$((FAILED_TESTS + 1))
        return 1
    fi
}

# ============================================
# 1. Docker 环境测试
# ============================================
print_section "1. Docker 环境测试"

run_test "Docker 已安装" "command -v docker"
run_test "Docker 服务运行中" "docker ps"
run_test "nvidia-docker 可用" "docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi"
run_test "容器正在运行" "docker ps | grep stepaudio2"

# ============================================
# 2. GPU 检测测试
# ============================================
print_section "2. GPU 检测测试"

run_test "nvidia-smi 可用" "nvidia-smi"
run_test "GPU 可访问" "nvidia-smi --query-gpu=name --format=csv,noheader"

echo ""
echo "GPU 信息:"
nvidia-smi --query-gpu=index,name,memory.total,memory.used --format=csv,noheader | \
    awk -F', ' '{printf "  GPU %s: %s - %s / %s\n", $1, $2, $4, $3}'

# ============================================
# 3. 服务端口测试
# ============================================
print_section "3. 服务端口测试"

PORT=${PORT:-8000}
UI_PORT=${UI_PORT:-7862}
MCP_PORT=${MCP_PORT:-8001}

run_test "API 端口可访问" "curl -f http://localhost:$PORT/health"
run_test "Swagger 文档可访问" "curl -f http://localhost:$PORT/docs"
run_test "HTML UI 可访问" "curl -f http://localhost:$PORT/"

# ============================================
# 4. API 功能测试
# ============================================
print_section "4. API 功能测试"

# 健康检查
print_test "健康检查 API"
HEALTH_RESPONSE=$(curl -s http://localhost:$PORT/health)
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    print_pass "健康检查 API"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    print_fail "健康检查 API"
    FAILED_TESTS=$((FAILED_TESTS + 1))
fi
TOTAL_TESTS=$((TOTAL_TESTS + 1))

# GPU 状态
print_test "GPU 状态 API"
GPU_STATUS=$(curl -s http://localhost:$PORT/gpu/status)
if echo "$GPU_STATUS" | grep -q "model_location"; then
    print_pass "GPU 状态 API"
    PASSED_TESTS=$((PASSED_TESTS + 1))
    echo "  GPU 状态: $GPU_STATUS"
else
    print_fail "GPU 状态 API"
    FAILED_TESTS=$((FAILED_TESTS + 1))
fi
TOTAL_TESTS=$((TOTAL_TESTS + 1))

# GPU 卸载
print_test "GPU 卸载 API"
OFFLOAD_RESPONSE=$(curl -s -X POST http://localhost:$PORT/gpu/offload)
if echo "$OFFLOAD_RESPONSE" | grep -q "success"; then
    print_pass "GPU 卸载 API"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    print_fail "GPU 卸载 API"
    FAILED_TESTS=$((FAILED_TESTS + 1))
fi
TOTAL_TESTS=$((TOTAL_TESTS + 1))

# ============================================
# 5. GPU 显存管理测试
# ============================================
print_section "5. GPU 显存管理测试"

echo "初始显存状态:"
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits

print_test "测试 GPU 懒加载"
echo "  发送第一个请求（预期：20-30秒，模型加载到 GPU）..."
START_TIME=$(date +%s)

# 创建测试音频文件（如果不存在）
if [ ! -f "assets/test.wav" ]; then
    echo "  创建测试音频文件..."
    # 使用已有的测试文件
    cp assets/default_female.wav assets/test.wav 2>/dev/null || true
fi

# 发送 ASR 请求
if [ -f "assets/test.wav" ]; then
    RESPONSE=$(curl -s -X POST http://localhost:$PORT/api/asr \
        -F "file=@assets/test.wav" \
        -F "system_prompt=请记录下你所听到的语音内容。")
    
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    
    if echo "$RESPONSE" | grep -q "text"; then
        print_pass "GPU 懒加载测试 (耗时: ${DURATION}秒)"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        print_fail "GPU 懒加载测试"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
else
    echo "  跳过（测试文件不存在）"
fi
TOTAL_TESTS=$((TOTAL_TESTS + 1))

echo ""
echo "加载后显存状态:"
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits

print_test "测试 GPU 即用即卸"
echo "  手动卸载 GPU..."
curl -s -X POST http://localhost:$PORT/gpu/offload > /dev/null
sleep 3

echo ""
echo "卸载后显存状态:"
MEMORY_AFTER=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)
echo "  显存占用: ${MEMORY_AFTER}MB"

if [ "$MEMORY_AFTER" -lt 1000 ]; then
    print_pass "GPU 即用即卸测试 (显存 < 1GB)"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    print_fail "GPU 即用即卸测试 (显存仍然较高)"
    FAILED_TESTS=$((FAILED_TESTS + 1))
fi
TOTAL_TESTS=$((TOTAL_TESTS + 1))

print_test "测试 GPU 快速恢复"
echo "  发送第二个请求（预期：2-5秒，从 CPU 恢复）..."
START_TIME=$(date +%s)

if [ -f "assets/test.wav" ]; then
    RESPONSE=$(curl -s -X POST http://localhost:$PORT/api/asr \
        -F "file=@assets/test.wav" \
        -F "system_prompt=请记录下你所听到的语音内容。")
    
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    
    if [ "$DURATION" -lt 10 ]; then
        print_pass "GPU 快速恢复测试 (耗时: ${DURATION}秒)"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        print_fail "GPU 快速恢复测试 (耗时过长: ${DURATION}秒)"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
else
    echo "  跳过（测试文件不存在）"
fi
TOTAL_TESTS=$((TOTAL_TESTS + 1))

# ============================================
# 6. 文件结构测试
# ============================================
print_section "6. 文件结构测试"

run_test "Dockerfile 存在" "[ -f Dockerfile.stepaudio2 ]"
run_test "docker-compose.yml 存在" "[ -f docker-compose.yml ]"
run_test ".env.example 存在" "[ -f .env.example ]"
run_test "start.sh 存在" "[ -f start.sh ]"
run_test "gpu_manager.py 存在" "[ -f gpu_manager.py ]"
run_test "api.py 存在" "[ -f api.py ]"
run_test "mcp_server.py 存在" "[ -f mcp_server.py ]"
run_test "ui_template.html 存在" "[ -f ui_template.html ]"
run_test "README.md 存在" "[ -f README.md ]"
run_test "GPU_MANAGEMENT.md 存在" "[ -f GPU_MANAGEMENT.md ]"
run_test "MCP_GUIDE.md 存在" "[ -f MCP_GUIDE.md ]"

# ============================================
# 7. 日志测试
# ============================================
print_section "7. 日志测试"

run_test "日志目录存在" "[ -d logs ]"
run_test "输出目录存在" "[ -d output ]"

if [ -f "logs/api.log" ]; then
    echo ""
    echo "最近的日志条目:"
    tail -n 5 logs/api.log | sed 's/^/  /'
fi

# ============================================
# 测试总结
# ============================================
print_section "测试总结"

echo "总测试数: $TOTAL_TESTS"
echo -e "${GREEN}通过: $PASSED_TESTS${NC}"
echo -e "${RED}失败: $FAILED_TESTS${NC}"
echo ""

if [ $FAILED_TESTS -eq 0 ]; then
    echo -e "${GREEN}✅ 所有测试通过！${NC}"
    echo ""
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║  系统已就绪，可以开始使用                                 ║"
    echo "╠════════════════════════════════════════════════════════════╣"
    echo "║  Web UI:        http://0.0.0.0:$PORT                         ║"
    echo "║  API 文档:      http://0.0.0.0:$PORT/docs                    ║"
    echo "║  健康检查:      http://0.0.0.0:$PORT/health                  ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    exit 0
else
    echo -e "${RED}❌ 部分测试失败，请检查日志${NC}"
    echo ""
    echo "查看详细日志:"
    echo "  docker-compose logs"
    echo "  cat logs/api.log"
    exit 1
fi
