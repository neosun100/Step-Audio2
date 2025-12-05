# Step-Audio 2

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<div align="center">
  <img src="assets/logo.png" height=100>
</div>

<div align="center">

[![License](https://img.shields.io/badge/License-Apache%202.0-blue)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)](https://www.docker.com/)
[![GPU](https://img.shields.io/badge/GPU-Optimized-green?logo=nvidia)](https://www.nvidia.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://www.python.org/)

</div>

## 📖 项目简介

Step-Audio 2 是一个端到端的多模态大语言模型，专为工业级音频理解和语音对话设计，具备**智能 GPU 显存管理**和**生产就绪的 Docker 部署**能力。

### ✨ 核心特性

- 🎯 **高级音频理解**：业界领先的 ASR、音频推理和副语言信息分析
- 🗣️ **智能语音对话**：自然且符合上下文的交互体验
- 🧠 **情感推理**：分析年龄、情绪等副语言线索
- 🔧 **工具调用 & RAG**：访问真实世界知识，减少幻觉
- ⚡ **智能 GPU 管理**：懒加载 + 即用即卸 + 快速恢复（空闲时显存 < 1GB）
- 🐳 **生产就绪**：一键 Docker 部署，自动选择 GPU
- 🌐 **三种访问模式**：现代化 Web UI + RESTful API + MCP 工具

---

## 🚀 快速开始

### 前置要求

- Docker 20.10+
- NVIDIA 驱动 525+
- NVIDIA Container Toolkit
- 16GB+ 显存的 GPU

### 一键启动

```bash
# 1. 克隆仓库
git clone https://github.com/neosun100/Step-Audio2.git
cd Step-Audio2

# 2. 下载模型
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini

# 3. 启动服务（自动选择最空闲的 GPU）
./start.sh api
```

### 访问服务

- **Web UI**: http://0.0.0.0:8000
- **API 文档**: http://0.0.0.0:8000/docs
- **健康检查**: http://0.0.0.0:8000/health

---

## 📦 安装部署

### 方式一：Docker（推荐）

#### 使用 Docker Compose

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑配置（可选）
nano .env

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

#### 使用 Docker Run

```bash
docker run -d \
  --name stepaudio2 \
  --gpus all \
  --runtime nvidia \
  -p 8000:8000 \
  -p 7862:7862 \
  -v $(pwd)/Step-Audio-2-mini:/app/Step-Audio-2-mini:ro \
  -v $(pwd)/output:/app/output \
  -v $(pwd)/logs:/app/logs \
  -e MODE=api \
  -e GPU_IDLE_TIMEOUT=600 \
  stepaudio2:latest
```

### 方式二：直接安装

```bash
# 1. 创建环境
conda create -n stepaudio2 python=3.10
conda activate stepaudio2

# 2. 安装依赖
pip install torch==2.3.0+cu121 torchaudio==2.3.0+cu121 --index-url https://download.pytorch.org/whl/cu121
pip install transformers==4.49.0 librosa onnxruntime s3tokenizer diffusers hyperpyyaml gradio flask flask-cors flasgger fastmcp python-dotenv

# 3. 下载模型
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini

# 4. 启动服务
python api.py  # API 模式
# 或
python web_demo.py  # UI 模式
# 或
python mcp_server.py  # MCP 模式
```

---

## ⚙️ 配置说明

### 环境变量

`.env` 文件中的核心配置：

```bash
# 运行模式
MODE=api  # ui, api, mcp

# GPU 配置
NVIDIA_VISIBLE_DEVICES=0  # 由 start.sh 自动选择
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

完整配置请参考 [.env.example](.env.example)。

---

## 💻 使用方式

### 模式一：Web UI

现代化响应式界面，支持多语言（中英日繁）和深色/浅色主题。

```bash
./start.sh api
# 访问：http://0.0.0.0:8000
```

**功能特性**：
- 拖拽上传音频文件
- 实时 GPU 监控
- 所有参数可配置
- 多语言支持

### 模式二：RESTful API

标准 REST API，带 Swagger 文档。

```bash
# 语音识别（ASR）
curl -X POST http://localhost:8000/api/asr \
  -F "file=@audio.wav" \
  -F "system_prompt=请记录下你所听到的语音内容。"

# 语音合成（TTS）
curl -X POST http://localhost:8000/api/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "你好，我是小跃。"}' \
  --output output.wav

# 语音对话
curl -X POST http://localhost:8000/api/chat \
  -F "file=@audio.wav" \
  -F "system_prompt=你是一个友好的助手。"

# GPU 管理
curl http://localhost:8000/gpu/status
curl -X POST http://localhost:8000/gpu/offload
```

**API 文档**：http://localhost:8000/docs

### 模式三：MCP 工具

为 AI Agent 提供程序化访问。

```bash
./start.sh mcp
```

**可用工具**：
- `transcribe_audio` - 语音识别
- `synthesize_speech` - 语音合成
- `chat_with_audio` - 语音对话
- `get_gpu_status` - GPU 状态查询
- `offload_gpu` - 手动卸载 GPU

详见 [MCP_GUIDE.md](MCP_GUIDE.md)。

---

## 🎮 GPU 智能管理

### 工作原理

```
未加载 ──20-30秒──→ GPU ──2秒──→ CPU ──2-5秒──→ GPU
  ↑                                    ↓
  └──────────超时/手动释放──────────────┘
```

### 性能指标

| 操作 | 时间 | 显存占用 |
|------|------|----------|
| 首次加载 | 20-30秒 | ~15GB |
| GPU → CPU | 2秒 | <1GB |
| CPU → GPU | 2-5秒 | ~15GB |
| 完全释放 | 1秒 | 0GB |

### 监控方式

```bash
# 实时 GPU 监控
watch -n 1 nvidia-smi

# 查看 GPU 状态
curl http://localhost:8000/gpu/status

# 手动控制
curl -X POST http://localhost:8000/gpu/offload  # 卸载
curl -X POST http://localhost:8000/gpu/release  # 释放
```

详见 [GPU_MANAGEMENT.md](GPU_MANAGEMENT.md)。

---

## 📁 项目结构

```
Step-Audio2/
├── 🐳 Docker 配置
│   ├── Dockerfile.stepaudio2
│   ├── docker-compose.yml
│   └── .env.example
├── 🚀 启动脚本
│   └── start.sh
├── 🎮 核心代码
│   ├── gpu_manager.py      # ⭐ GPU 智能管理器
│   ├── api.py              # RESTful API
│   ├── mcp_server.py       # MCP 工具
│   └── ui_template.html    # 现代化 Web UI
├── 🧪 测试
│   ├── test_all.sh
│   └── test_api.sh
└── 📚 文档
    ├── QUICK_REFERENCE.md
    ├── DEPLOYMENT_GUIDE.md
    ├── GPU_MANAGEMENT.md
    └── MCP_GUIDE.md
```

---

## 🛠️ 技术栈

- **框架**：PyTorch 2.3+, Transformers 4.49
- **模型**：Qwen2-Audio, Qwen2.5-7B
- **音频**：librosa, onnxruntime, CosyVoice
- **API**：Flask, FastMCP
- **UI**：Gradio, HTML/CSS/JS
- **部署**：Docker, Docker Compose
- **GPU**：CUDA 12.1, cuDNN 8

---

## 🧪 测试验证

```bash
# 运行所有测试
./test_all.sh

# 测试 API
./test_api.sh

# 手动验证
curl http://localhost:8000/health
curl http://localhost:8000/gpu/status
nvidia-smi
```

---

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📝 更新日志

### v1.0.0 (2025-12-06)

- ✅ 初始版本发布
- ✅ GPU 智能管理（懒加载 + 即用即卸）
- ✅ 三种访问模式（Web UI + API + MCP）
- ✅ Docker 部署，自动选择 GPU
- ✅ 多语言 UI（中英日繁）
- ✅ 完整文档（8 个文档）

---

## 📄 许可证

本项目采用 [Apache 2.0](LICENSE) 许可证。

---

## 🙏 致谢

- [Qwen2-Audio](https://github.com/QwenLM/Qwen2-Audio)
- [CosyVoice](https://github.com/FunAudioLLM/CosyVoice)
- [Transformers](https://github.com/huggingface/transformers)

---

## 📚 文档

- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - 快速参考指南
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - 完整部署指南
- **[GPU_MANAGEMENT.md](GPU_MANAGEMENT.md)** - GPU 管理详解
- **[MCP_GUIDE.md](MCP_GUIDE.md)** - MCP 使用指南

---

## 📞 联系方式

- **GitHub Issues**: https://github.com/neosun100/Step-Audio2/issues
- **原项目**: https://github.com/stepfun-ai/Step-Audio2
- **技术报告**: https://arxiv.org/pdf/2507.16632

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Step-Audio2&type=Date)](https://star-history.com/#neosun100/Step-Audio2&Date)

---

## 📱 关注我们

![公众号](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)

---

<div align="center">

**用 ❤️ 为 Step-Audio2 打造**

如果这个项目对你有帮助，请给我们一个 ⭐！

</div>
