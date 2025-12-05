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

## 📖 Introduction

Step-Audio 2 is an end-to-end multimodal large language model for industry-strength audio understanding and speech conversation, featuring **intelligent GPU memory management** and **production-ready Docker deployment**.

### ✨ Key Features

- 🎯 **Advanced Audio Understanding**: State-of-the-art ASR, audio reasoning, and paralinguistic information analysis
- 🗣️ **Intelligent Speech Conversation**: Natural and contextually appropriate interactions
- 🧠 **Emotional Reasoning**: Analyzes age, emotion, and other paralinguistic cues
- 🔧 **Tool Calling & RAG**: Access real-world knowledge with fewer hallucinations
- ⚡ **Smart GPU Management**: Lazy loading + instant offload + fast recovery (< 1GB VRAM when idle)
- 🐳 **Production Ready**: One-command Docker deployment with auto GPU selection
- 🌐 **Three Access Modes**: Modern Web UI + RESTful API + MCP Tools

---

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- NVIDIA Driver 525+
- NVIDIA Container Toolkit
- GPU with 16GB+ VRAM

### One-Command Launch

```bash
# 1. Clone repository
git clone https://github.com/neosun100/Step-Audio2.git
cd Step-Audio2

# 2. Download model
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini

# 3. Start service (auto-selects least busy GPU)
./start.sh api
```

### Access Services

- **Web UI**: http://0.0.0.0:8000
- **API Docs**: http://0.0.0.0:8000/docs
- **Health Check**: http://0.0.0.0:8000/health

---

## 📦 Installation

### Method 1: Docker (Recommended)

#### Using Docker Compose

```bash
# Copy environment template
cp .env.example .env

# Edit configuration (optional)
nano .env

# Start with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f
```

#### Using Docker Run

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

### Method 2: Direct Installation

```bash
# 1. Create environment
conda create -n stepaudio2 python=3.10
conda activate stepaudio2

# 2. Install dependencies
pip install torch==2.3.0+cu121 torchaudio==2.3.0+cu121 --index-url https://download.pytorch.org/whl/cu121
pip install transformers==4.49.0 librosa onnxruntime s3tokenizer diffusers hyperpyyaml gradio flask flask-cors flasgger fastmcp python-dotenv

# 3. Download model
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini

# 4. Start service
python api.py  # API mode
# or
python web_demo.py  # UI mode
# or
python mcp_server.py  # MCP mode
```

---

## ⚙️ Configuration

### Environment Variables

Key configurations in `.env`:

```bash
# Run mode
MODE=api  # ui, api, mcp

# GPU configuration
NVIDIA_VISIBLE_DEVICES=0  # Auto-selected by start.sh
GPU_IDLE_TIMEOUT=600      # Idle timeout (seconds)

# Ports
PORT=8000       # API port
UI_PORT=7862    # UI port
MCP_PORT=8001   # MCP port

# Model
MODEL_PATH=Step-Audio-2-mini
PROMPT_WAV=assets/default_female.wav

# Generation parameters
MAX_NEW_TOKENS=4096
TEMPERATURE=0.7
TOP_P=0.9
REPETITION_PENALTY=1.05
```

See [.env.example](.env.example) for complete configuration.

---

## 💻 Usage

### Mode 1: Web UI

Modern, responsive interface with multi-language support (EN/CN/TW/JP) and dark/light themes.

```bash
./start.sh api
# Access: http://0.0.0.0:8000
```

**Features**:
- Drag-and-drop audio upload
- Real-time GPU monitoring
- All parameters configurable
- Multi-language support

### Mode 2: RESTful API

Standard REST API with Swagger documentation.

```bash
# Speech Recognition (ASR)
curl -X POST http://localhost:8000/api/asr \
  -F "file=@audio.wav" \
  -F "system_prompt=Transcribe the audio content."

# Text-to-Speech (TTS)
curl -X POST http://localhost:8000/api/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, I am Step-Audio 2."}' \
  --output output.wav

# Speech Chat
curl -X POST http://localhost:8000/api/chat \
  -F "file=@audio.wav" \
  -F "system_prompt=You are a friendly assistant."

# GPU Management
curl http://localhost:8000/gpu/status
curl -X POST http://localhost:8000/gpu/offload
```

**API Documentation**: http://localhost:8000/docs

### Mode 3: MCP Tools

Programmatic access for AI agents.

```bash
./start.sh mcp
```

**Available Tools**:
- `transcribe_audio` - Speech recognition
- `synthesize_speech` - Text-to-speech
- `chat_with_audio` - Speech conversation
- `get_gpu_status` - GPU status query
- `offload_gpu` - Manual GPU offload

See [MCP_GUIDE.md](MCP_GUIDE.md) for details.

---

## 🎮 GPU Smart Management

### How It Works

```
Unloaded ──20-30s──→ GPU ──2s──→ CPU ──2-5s──→ GPU
  ↑                                    ↓
  └──────────timeout/manual────────────┘
```

### Performance Metrics

| Operation | Time | VRAM |
|-----------|------|------|
| First Load | 20-30s | ~15GB |
| GPU → CPU | 2s | <1GB |
| CPU → GPU | 2-5s | ~15GB |
| Full Release | 1s | 0GB |

### Monitoring

```bash
# Real-time GPU monitoring
watch -n 1 nvidia-smi

# Check GPU status
curl http://localhost:8000/gpu/status

# Manual control
curl -X POST http://localhost:8000/gpu/offload  # Offload
curl -X POST http://localhost:8000/gpu/release  # Release
```

See [GPU_MANAGEMENT.md](GPU_MANAGEMENT.md) for details.

---

## 📁 Project Structure

```
Step-Audio2/
├── 🐳 Docker Configuration
│   ├── Dockerfile.stepaudio2
│   ├── docker-compose.yml
│   └── .env.example
├── 🚀 Launch Scripts
│   └── start.sh
├── 🎮 Core Code
│   ├── gpu_manager.py      # ⭐ GPU Smart Manager
│   ├── api.py              # RESTful API
│   ├── mcp_server.py       # MCP Tools
│   └── ui_template.html    # Modern Web UI
├── 🧪 Tests
│   ├── test_all.sh
│   └── test_api.sh
└── 📚 Documentation
    ├── QUICK_REFERENCE.md
    ├── DEPLOYMENT_GUIDE.md
    ├── GPU_MANAGEMENT.md
    └── MCP_GUIDE.md
```

---

## 🛠️ Tech Stack

- **Framework**: PyTorch 2.3+, Transformers 4.49
- **Model**: Qwen2-Audio, Qwen2.5-7B
- **Audio**: librosa, onnxruntime, CosyVoice
- **API**: Flask, FastMCP
- **UI**: Gradio, HTML/CSS/JS
- **Deployment**: Docker, Docker Compose
- **GPU**: CUDA 12.1, cuDNN 8

---

## 🧪 Testing

```bash
# Run all tests
./test_all.sh

# Test API
./test_api.sh

# Manual verification
curl http://localhost:8000/health
curl http://localhost:8000/gpu/status
nvidia-smi
```

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 Changelog

### v1.0.0 (2025-12-06)

- ✅ Initial release
- ✅ GPU smart management (lazy loading + instant offload)
- ✅ Three access modes (Web UI + API + MCP)
- ✅ Docker deployment with auto GPU selection
- ✅ Multi-language UI (EN/CN/TW/JP)
- ✅ Complete documentation (8 docs)

---

## 📄 License

This project is licensed under the [Apache 2.0](LICENSE) License.

---

## 🙏 Acknowledgments

- [Qwen2-Audio](https://github.com/QwenLM/Qwen2-Audio)
- [CosyVoice](https://github.com/FunAudioLLM/CosyVoice)
- [Transformers](https://github.com/huggingface/transformers)

---

## 📚 Documentation

- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Quick reference guide
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Complete deployment guide
- **[GPU_MANAGEMENT.md](GPU_MANAGEMENT.md)** - GPU management details
- **[MCP_GUIDE.md](MCP_GUIDE.md)** - MCP usage guide

---

## 📞 Contact

- **GitHub Issues**: https://github.com/neosun100/Step-Audio2/issues
- **Original Project**: https://github.com/stepfun-ai/Step-Audio2
- **Technical Report**: https://arxiv.org/pdf/2507.16632

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Step-Audio2&type=Date)](https://star-history.com/#neosun100/Step-Audio2&Date)

---

## 📱 Follow Us

![公众号](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)

---

<div align="center">

**Made with ❤️ for Step-Audio2**

If this project helps you, please give it a ⭐!

</div>
