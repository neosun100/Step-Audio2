# Step-Audio2 完整部署指南

## 📋 目录

- [系统要求](#系统要求)
- [快速开始](#快速开始)
- [三种访问模式](#三种访问模式)
- [GPU 智能管理](#gpu-智能管理)
- [配置说明](#配置说明)
- [测试验证](#测试验证)
- [常见问题](#常见问题)
- [性能优化](#性能优化)

---

## 系统要求

### 硬件要求
- **GPU**: NVIDIA GPU with 16GB+ VRAM (推荐 24GB+)
- **CPU**: 8+ cores
- **RAM**: 32GB+ (推荐 64GB+)
- **存储**: 50GB+ 可用空间

### 软件要求
- **操作系统**: Linux (Ubuntu 20.04+ 推荐)
- **Docker**: 20.10+
- **NVIDIA Driver**: 525+
- **NVIDIA Container Toolkit**: 已安装并配置
- **CUDA**: 12.1+ (通过 Docker 镜像提供)

### 验证环境

```bash
# 检查 Docker
docker --version

# 检查 NVIDIA 驱动
nvidia-smi

# 检查 nvidia-docker
docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi
```

---

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/stepfun-ai/Step-Audio2.git
cd Step-Audio2
```

### 2. 下载模型

```bash
# 安装 git-lfs
git lfs install

# 下载模型（三选一）
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini
# git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini-Base
# git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini-Think
```

### 3. 配置环境变量

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置（可选）
nano .env
```

### 4. 一键启动

```bash
# 启动 API 服务（默认）
./start.sh

# 或启动 UI 界面
./start.sh ui

# 或启动 MCP 服务
./start.sh mcp
```

启动脚本会自动：
- ✅ 检查依赖环境
- ✅ 选择显存占用最少的 GPU
- ✅ 构建 Docker 镜像（首次运行）
- ✅ 启动容器
- ✅ 显示访问信息

### 5. 访问服务

**API 模式**:
- Web UI: http://0.0.0.0:8000
- API 文档: http://0.0.0.0:8000/docs
- 健康检查: http://0.0.0.0:8000/health

**UI 模式**:
- Gradio 界面: http://0.0.0.0:7862

**MCP 模式**:
- MCP 端口: 8001

---

## 三种访问模式

### 模式一：Web UI（推荐初学者）

**特点**:
- ✅ 现代化响应式设计
- ✅ 支持深色模式
- ✅ 多语言支持（中英日繁）
- ✅ 所有参数可视化配置
- ✅ 实时 GPU 状态监控
- ✅ 拖拽上传音频文件

**启动**:
```bash
./start.sh api  # API 模式包含 HTML UI
# 或
./start.sh ui   # Gradio UI
```

**访问**: http://0.0.0.0:8000 (API 模式) 或 http://0.0.0.0:7862 (UI 模式)

**功能**:
- 音频上传和处理
- 文本输入
- 参数实时调整
- GPU 显存管理
- 结果下载

---

### 模式二：RESTful API（推荐开发者）

**特点**:
- ✅ 标准 RESTful 接口
- ✅ Swagger 自动文档
- ✅ 支持异步处理
- ✅ 完整的错误处理
- ✅ GPU 状态查询

**启动**:
```bash
./start.sh api
```

**主要端点**:

#### 1. 健康检查
```bash
curl http://localhost:8000/health
```

#### 2. GPU 状态
```bash
curl http://localhost:8000/gpu/status
```

#### 3. 语音识别（ASR）
```bash
curl -X POST http://localhost:8000/api/asr \
  -F "file=@audio.wav" \
  -F "system_prompt=请记录下你所听到的语音内容。" \
  -F "max_new_tokens=256"
```

#### 4. 语音合成（TTS）
```bash
curl -X POST http://localhost:8000/api/tts \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，我是小跃。",
    "prompt_wav": "assets/default_female.wav"
  }' \
  --output output.wav
```

#### 5. 语音对话
```bash
curl -X POST http://localhost:8000/api/chat \
  -F "file=@audio.wav" \
  -F "system_prompt=你是一个友好的助手。" \
  -F "max_new_tokens=4096" \
  -F "temperature=0.7"
```

#### 6. GPU 管理
```bash
# 手动卸载 GPU
curl -X POST http://localhost:8000/gpu/offload

# 完全释放
curl -X POST http://localhost:8000/gpu/release

# 更新超时
curl -X POST http://localhost:8000/gpu/timeout \
  -H "Content-Type: application/json" \
  -d '{"timeout": 600}'
```

**Swagger 文档**: http://localhost:8000/docs

---

### 模式三：MCP 接口（推荐 AI Agent）

**特点**:
- ✅ Model Context Protocol 标准
- ✅ 程序化访问
- ✅ 工具函数封装
- ✅ 类型安全
- ✅ 与 API 共享 GPU 管理器

**启动**:
```bash
./start.sh mcp
```

**配置 MCP 客户端**:

在 MCP 客户端配置文件中添加：

```json
{
  "mcpServers": {
    "Step-Audio2": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "stepaudio2",
        "python3",
        "mcp_server.py"
      ],
      "env": {
        "GPU_IDLE_TIMEOUT": "600"
      }
    }
  }
}
```

**可用工具**:

1. `transcribe_audio` - 语音识别
2. `synthesize_speech` - 语音合成
3. `chat_with_audio` - 语音对话
4. `get_gpu_status` - GPU 状态查询
5. `offload_gpu` - 手动卸载 GPU
6. `release_gpu` - 完全释放 GPU

**使用示例**:

```python
from mcp import ClientSession

async with ClientSession() as session:
    # 语音识别
    result = await session.call_tool("transcribe_audio", {
        "audio_path": "/path/to/audio.wav",
        "system_prompt": "请记录下你所听到的语音内容。"
    })
    
    # 查看 GPU 状态
    status = await session.call_tool("get_gpu_status", {})
    
    # 手动卸载
    await session.call_tool("offload_gpu", {})
```

详细文档: [MCP_GUIDE.md](MCP_GUIDE.md)

---

## GPU 智能管理

### 核心特性

Step-Audio2 实现了业界领先的 GPU 显存智能管理系统：

#### 1. 懒加载（Lazy Loading）
- **首次请求**: 20-30秒，从磁盘加载模型到 GPU
- **后续请求**: 直接使用 GPU 上的模型
- **优势**: 启动快，按需加载

#### 2. 即用即卸（Immediate Offload）
- **任务完成**: 立即将模型从 GPU 转移到 CPU（2秒）
- **显存释放**: 显存占用 < 1GB
- **优势**: 多模型/多容器共享 GPU

#### 3. 快速恢复（Fast Recovery）
- **CPU 缓存**: 模型保留在 CPU 内存
- **恢复速度**: 2-5秒从 CPU 转移到 GPU
- **优势**: 比重新加载快 5-10 倍

#### 4. 自动释放（Auto Release）
- **空闲检测**: 监控模型使用情况
- **超时释放**: 超过设定时间自动从 CPU 释放
- **优势**: 自动管理，无需人工干预

### 状态转换流程

```
未加载 ──首次请求(20-30s)──→ GPU ──任务完成(2s)──→ CPU ──新请求(2-5s)──→ GPU
  ↑                                                      ↓
  └────────────────────超时/手动释放(1s)─────────────────┘
```

### 配置参数

在 `.env` 文件中配置：

```bash
# GPU 空闲超时时间（秒）
# 推荐值: 300-900 (5-15分钟)
GPU_IDLE_TIMEOUT=600
```

### 手动控制

#### API 方式
```bash
# 查看状态
curl http://localhost:8000/gpu/status

# 手动卸载（GPU → CPU）
curl -X POST http://localhost:8000/gpu/offload

# 完全释放（CPU → 未加载）
curl -X POST http://localhost:8000/gpu/release

# 更新超时
curl -X POST http://localhost:8000/gpu/timeout \
  -H "Content-Type: application/json" \
  -d '{"timeout": 600}'
```

#### UI 方式
- 在 Web UI 的 "GPU Management" 面板中操作
- 实时查看 GPU 状态和显存占用
- 调整空闲超时时间

### 监控 GPU

```bash
# 实时监控
watch -n 1 nvidia-smi

# 查看容器内 GPU 使用
docker exec stepaudio2 nvidia-smi

# 查看日志
docker-compose logs -f | grep GPU
```

详细文档: [GPU_MANAGEMENT.md](GPU_MANAGEMENT.md)

---

## 配置说明

### 环境变量

完整的环境变量列表见 [.env.example](.env.example)

**核心配置**:

```bash
# 运行模式
MODE=api  # ui, api, mcp

# GPU 配置
NVIDIA_VISIBLE_DEVICES=0  # GPU ID（自动选择）
GPU_IDLE_TIMEOUT=600      # 空闲超时（秒）

# 端口配置
PORT=8000       # API 端口
UI_PORT=7862    # UI 端口
MCP_PORT=8001   # MCP 端口

# 模型配置
MODEL_PATH=Step-Audio-2-mini
PROMPT_WAV=assets/default_female.wav

# 生成参数
MAX_NEW_TOKENS=4096
TEMPERATURE=0.7
TOP_P=0.9
REPETITION_PENALTY=1.05
```

### Docker Compose 配置

编辑 `docker-compose.yml` 可以调整：
- GPU 资源限制
- 内存限制
- CPU 限制
- 挂载目录
- 网络配置

### 模型选择

项目支持三个模型：

1. **Step-Audio-2-mini** (推荐)
   - 平衡性能和质量
   - 16GB+ VRAM

2. **Step-Audio-2-mini-Base**
   - 基础版本
   - 更快的推理速度

3. **Step-Audio-2-mini-Think**
   - 增强推理能力
   - 更高的质量

在 `.env` 中设置：
```bash
MODEL_PATH=Step-Audio-2-mini-Think
```

---

## 测试验证

### 自动化测试

运行完整测试套件：

```bash
./test_all.sh
```

测试内容：
- ✅ Docker 环境
- ✅ GPU 检测
- ✅ 服务端口
- ✅ API 功能
- ✅ GPU 显存管理
- ✅ 文件结构
- ✅ 日志系统

### 手动测试

#### 1. 测试 API

```bash
# 健康检查
curl http://localhost:8000/health

# GPU 状态
curl http://localhost:8000/gpu/status

# ASR 测试
curl -X POST http://localhost:8000/api/asr \
  -F "file=@assets/default_female.wav" \
  -F "system_prompt=请记录下你所听到的语音内容。"
```

#### 2. 测试 UI

1. 打开浏览器访问 http://localhost:8000
2. 上传音频文件或输入文本
3. 调整参数
4. 点击"处理"
5. 查看结果

#### 3. 测试 GPU 管理

```bash
# 初始状态
nvidia-smi

# 发送请求（模型加载到 GPU）
curl -X POST http://localhost:8000/api/asr \
  -F "file=@assets/default_female.wav"

# 查看显存（应该增加）
nvidia-smi

# 手动卸载
curl -X POST http://localhost:8000/gpu/offload

# 查看显存（应该减少到 < 1GB）
nvidia-smi

# 再次请求（快速恢复）
curl -X POST http://localhost:8000/api/asr \
  -F "file=@assets/default_female.wav"
```

---

## 常见问题

### Q1: 容器启动失败

**检查**:
```bash
# 查看日志
docker-compose logs

# 检查 GPU
nvidia-smi

# 检查端口占用
netstat -tulpn | grep 8000
```

**解决**:
- 确保 nvidia-docker 正确安装
- 确保端口未被占用
- 检查模型文件是否存在

### Q2: GPU 显存不足

**解决**:
1. 减少 `MAX_NEW_TOKENS`
2. 使用 Base 模型
3. 启用 GPU 智能管理
4. 调低 `GPU_IDLE_TIMEOUT`

### Q3: 推理速度慢

**优化**:
1. 确保模型在 GPU 上
2. 检查 GPU 利用率
3. 减少并发请求
4. 使用 SSD 存储模型

### Q4: 多 GPU 环境

**配置**:
```bash
# 手动指定 GPU
export NVIDIA_VISIBLE_DEVICES=1
./start.sh

# 或在 .env 中设置
NVIDIA_VISIBLE_DEVICES=1
```

### Q5: 端口冲突

**解决**:
```bash
# 修改 .env
PORT=8001
UI_PORT=7863

# 重启服务
docker-compose down
./start.sh
```

---

## 性能优化

### 1. GPU 优化

```bash
# 设置 GPU 性能模式
nvidia-smi -pm 1

# 设置最大功率
nvidia-smi -pl 300  # 根据 GPU 型号调整
```

### 2. Docker 优化

在 `docker-compose.yml` 中：

```yaml
deploy:
  resources:
    limits:
      cpus: '8'
      memory: 32G
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

### 3. 系统优化

```bash
# 增加文件描述符限制
ulimit -n 65536

# 优化网络
sysctl -w net.core.somaxconn=1024
```

### 4. 应用优化

在 `.env` 中：

```bash
# 减少并发
MAX_CONCURRENT_REQUESTS=2

# 缩短超时
REQUEST_TIMEOUT=180

# 优化生成参数
MAX_NEW_TOKENS=2048
DO_SAMPLE=false  # 使用贪婪解码
```

---

## 监控和日志

### 查看日志

```bash
# 实时日志
docker-compose logs -f

# 特定服务日志
docker-compose logs -f stepaudio2

# 应用日志
tail -f logs/api.log
```

### 监控 GPU

```bash
# 实时监控
watch -n 1 nvidia-smi

# 详细信息
nvidia-smi dmon -s pucvmet
```

### 监控容器

```bash
# 资源使用
docker stats stepaudio2

# 进程列表
docker top stepaudio2
```

---

## 维护和更新

### 更新代码

```bash
git pull
docker-compose down
docker-compose build
./start.sh
```

### 更新模型

```bash
cd Step-Audio-2-mini
git pull
cd ..
docker-compose restart
```

### 清理资源

```bash
# 停止服务
docker-compose down

# 清理缓存
rm -rf /tmp/stepaudio2/*
rm -rf output/*

# 清理 Docker
docker system prune -a
```

---

## 生产环境部署

### 安全建议

1. **使用 HTTPS**
   - 配置 Nginx 反向代理
   - 使用 Let's Encrypt 证书

2. **访问控制**
   - 添加 API 密钥认证
   - 限制 IP 访问
   - 使用防火墙

3. **资源限制**
   - 设置请求速率限制
   - 限制文件上传大小
   - 设置超时时间

### 高可用部署

1. **负载均衡**
   - 使用 Nginx/HAProxy
   - 多实例部署
   - 健康检查

2. **监控告警**
   - Prometheus + Grafana
   - 日志聚合（ELK）
   - 告警通知

3. **备份恢复**
   - 定期备份配置
   - 模型文件备份
   - 数据库备份（如有）

---

## 支持和反馈

- **GitHub Issues**: https://github.com/stepfun-ai/Step-Audio2/issues
- **文档**: [README.md](README.md)
- **技术报告**: https://arxiv.org/pdf/2507.16632

---

## 许可证

本项目采用 [Apache 2.0](LICENSE) 许可证。
