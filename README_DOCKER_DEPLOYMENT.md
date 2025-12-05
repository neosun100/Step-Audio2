# Step-Audio2 Docker 部署版

<div align="center">
  <img src="assets/logo.png" height=100>
</div>

<div align="center">
  
[![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)](https://www.docker.com/)
[![GPU](https://img.shields.io/badge/GPU-Optimized-green?logo=nvidia)](https://www.nvidia.com/)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue)](LICENSE)

</div>

## 🎯 核心特性

### ⚡ GPU 智能管理
- **懒加载**：按需加载，启动快（20-30秒）
- **即用即卸**：任务完成立即释放显存（2秒，< 1GB）
- **快速恢复**：CPU 缓存，快速恢复（2-5秒）
- **自动管理**：空闲超时自动释放

### 🚀 三种访问方式
- **Web UI**：现代化界面，多语言支持（中英日繁）
- **RESTful API**：标准接口，Swagger 文档
- **MCP 工具**：程序化访问，AI Agent 友好

### 🐳 生产就绪
- **Docker 化**：一键部署，环境隔离
- **自动 GPU 选择**：选择最空闲的 GPU
- **0.0.0.0 绑定**：对所有 IP 开放访问
- **健康检查**：自动重启

---

## 🚀 快速开始

### 前置要求

- Docker 20.10+
- NVIDIA Driver 525+
- NVIDIA Container Toolkit
- GPU with 16GB+ VRAM

### 一键启动

```bash
# 1. 克隆项目
git clone https://github.com/stepfun-ai/Step-Audio2.git
cd Step-Audio2

# 2. 下载模型
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini

# 3. 启动服务（自动选择最空闲 GPU）
./start.sh api
```

### 访问服务

- **Web UI**: http://0.0.0.0:8000
- **API 文档**: http://0.0.0.0:8000/docs
- **健康检查**: http://0.0.0.0:8000/health

---

## 📖 使用指南

### 模式一：Web UI

**特点**：
- ✅ 现代化响应式设计
- ✅ 深色/浅色主题
- ✅ 多语言（🇬🇧 🇨🇳 🇹🇼 🇯🇵）
- ✅ 所有参数可视化
- ✅ 实时 GPU 监控

**启动**：
```bash
./start.sh api  # 包含 HTML UI
```

**访问**：http://0.0.0.0:8000

---

### 模式二：RESTful API

**特点**：
- ✅ 标准 RESTful 接口
- ✅ Swagger 自动文档
- ✅ 完整错误处理
- ✅ GPU 状态查询

**启动**：
```bash
./start.sh api
```

**示例**：

```bash
# 语音识别
curl -X POST http://localhost:8000/api/asr \
  -F "file=@audio.wav" \
  -F "system_prompt=请记录下你所听到的语音内容。"

# 语音合成
curl -X POST http://localhost:8000/api/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "你好，我是小跃。"}' \
  --output output.wav

# GPU 状态
curl http://localhost:8000/gpu/status

# 手动卸载
curl -X POST http://localhost:8000/gpu/offload
```

**文档**：http://localhost:8000/docs

---

### 模式三：MCP 工具

**特点**：
- ✅ Model Context Protocol
- ✅ 程序化访问
- ✅ AI Agent 友好
- ✅ 类型安全

**启动**：
```bash
./start.sh mcp
```

**配置**：
```json
{
  "mcpServers": {
    "Step-Audio2": {
      "command": "docker",
      "args": ["exec", "-i", "stepaudio2", "python3", "mcp_server.py"]
    }
  }
}
```

**工具**：
- `transcribe_audio` - 语音识别
- `synthesize_speech` - 语音合成
- `chat_with_audio` - 语音对话
- `get_gpu_status` - GPU 状态
- `offload_gpu` - 手动卸载

详见：[MCP_GUIDE.md](MCP_GUIDE.md)

---

## 🎮 GPU 智能管理

### 工作原理

```
未加载 ──首次请求(20-30s)──→ GPU ──任务完成(2s)──→ CPU ──新请求(2-5s)──→ GPU
  ↑                                                      ↓
  └────────────────────超时/手动释放(1s)─────────────────┘
```

### 性能指标

| 操作 | 时间 | 显存占用 |
|------|------|----------|
| 首次加载 | 20-30秒 | ~15GB |
| GPU → CPU | 2秒 | < 1GB |
| CPU → GPU | 2-5秒 | ~15GB |
| 完全释放 | 1秒 | 0GB |

### 配置

在 `.env` 中设置：

```bash
# GPU 空闲超时（秒）
GPU_IDLE_TIMEOUT=600  # 10分钟
```

### 监控

```bash
# 实时监控
watch -n 1 nvidia-smi

# 查看状态
curl http://localhost:8000/gpu/status

# 手动控制
curl -X POST http://localhost:8000/gpu/offload  # 卸载
curl -X POST http://localhost:8000/gpu/release  # 释放
```

详见：[GPU_MANAGEMENT.md](GPU_MANAGEMENT.md)

---

## ⚙️ 配置

### 环境变量

复制并编辑 `.env`：

```bash
cp .env.example .env
nano .env
```

**核心配置**：

```bash
# 运行模式
MODE=api  # ui, api, mcp

# GPU 配置
NVIDIA_VISIBLE_DEVICES=0  # 自动选择
GPU_IDLE_TIMEOUT=600      # 10分钟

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

完整配置见：[.env.example](.env.example)

---

## 🧪 测试验证

### 自动化测试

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

### 手动测试

```bash
# 1. 健康检查
curl http://localhost:8000/health

# 2. GPU 状态
curl http://localhost:8000/gpu/status

# 3. 测试 ASR
curl -X POST http://localhost:8000/api/asr \
  -F "file=@assets/default_female.wav" \
  -F "system_prompt=请记录下你所听到的语音内容。"

# 4. 查看 GPU
nvidia-smi
```

---

## 🔧 常用命令

### Docker 管理

```bash
# 查看日志
docker-compose logs -f

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 查看状态
docker ps

# 进入容器
docker exec -it stepaudio2 bash
```

### GPU 监控

```bash
# 实时监控
watch -n 1 nvidia-smi

# 容器内监控
docker exec stepaudio2 nvidia-smi

# 查看 GPU 日志
docker-compose logs -f | grep GPU
```

---

## 📚 文档

- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - 完整部署指南
- **[GPU_MANAGEMENT.md](GPU_MANAGEMENT.md)** - GPU 管理详解
- **[MCP_GUIDE.md](MCP_GUIDE.md)** - MCP 使用指南
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - 快速参考
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - 项目总结

---

## 🐛 故障排查

### 容器启动失败

```bash
# 查看日志
docker-compose logs

# 检查 GPU
nvidia-smi

# 检查端口
netstat -tulpn | grep 8000
```

### GPU 显存不足

```bash
# 手动释放
curl -X POST http://localhost:8000/gpu/release

# 或在 .env 中减少 tokens
MAX_NEW_TOKENS=2048
```

### 端口冲突

```bash
# 修改 .env
PORT=8001

# 重启
docker-compose down && ./start.sh
```

---

## 🎯 性能优化

### GPU 优化

```bash
# 设置性能模式
nvidia-smi -pm 1

# 设置最大功率
nvidia-smi -pl 300
```

### 应用优化

在 `.env` 中：

```bash
# 减少并发
MAX_CONCURRENT_REQUESTS=2

# 使用贪婪解码
DO_SAMPLE=false

# 减少 tokens
MAX_NEW_TOKENS=2048
```

---

## 📊 架构

```
┌─────────────────────────────────────────────┐
│           GPU 资源管理器（共享）             │
│  - 懒加载：按需加载                          │
│  - 即用即卸：任务完成立即释放                │
│  - 快速恢复：CPU 缓存                        │
│  - 自动管理：空闲超时                        │
└─────────────────────────────────────────────┘
         ↓              ↓              ↓
    ┌────────┐    ┌────────┐    ┌────────┐
    │   UI   │    │  API   │    │  MCP   │
    │  Web   │    │  REST  │    │  Tool  │
    └────────┘    └────────┘    └────────┘
         ↓              ↓              ↓
    ┌─────────────────────────────────────┐
    │         Step-Audio2 模型             │
    │  - ASR: 语音识别                     │
    │  - TTS: 语音合成                     │
    │  - Chat: 语音对话                    │
    └─────────────────────────────────────┘
```

---

## 🌟 特色功能

### 1. 自动 GPU 选择

启动脚本自动选择显存占用最少的 GPU：

```bash
./start.sh api
# 自动扫描所有 GPU
# 选择显存占用最少的
# 设置 NVIDIA_VISIBLE_DEVICES
```

### 2. 多语言 UI

支持 4 种语言：
- 🇬🇧 English
- 🇨🇳 简体中文
- 🇹🇼 繁體中文
- 🇯🇵 日本語

### 3. 主题切换

- ☀️ 浅色模式
- 🌙 深色模式

### 4. 实时监控

- GPU 状态
- 显存占用
- 模型位置
- 空闲时间

---

## 📦 文件结构

```
Step-Audio2/
├── Dockerfile.stepaudio2          # Docker 镜像
├── docker-compose.yml             # Docker Compose
├── .env.example                   # 环境变量模板
├── start.sh                       # 一键启动脚本
├── gpu_manager.py                 # GPU 管理器
├── api.py                         # API 服务
├── mcp_server.py                  # MCP 服务器
├── ui_template.html               # 现代化 UI
├── web_demo.py                    # Gradio UI
├── run_service.py                 # 服务入口
├── test_all.sh                    # 测试脚本
└── docs/
    ├── DEPLOYMENT_GUIDE.md        # 部署指南
    ├── GPU_MANAGEMENT.md          # GPU 管理
    ├── MCP_GUIDE.md               # MCP 指南
    ├── QUICK_REFERENCE.md         # 快速参考
    └── PROJECT_SUMMARY.md         # 项目总结
```

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

本项目采用 [Apache 2.0](LICENSE) 许可证。

---

## 🔗 链接

- **GitHub**: https://github.com/stepfun-ai/Step-Audio2
- **技术报告**: https://arxiv.org/pdf/2507.16632
- **Hugging Face**: https://huggingface.co/stepfun-ai

---

## 💬 支持

- **Issues**: https://github.com/stepfun-ai/Step-Audio2/issues
- **Discussions**: https://github.com/stepfun-ai/Step-Audio2/discussions

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给我们一个 Star！**

Made with ❤️ by StepFun AI

</div>
