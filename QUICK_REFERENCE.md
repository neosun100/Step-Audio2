# Step-Audio2 快速参考

## 🚀 一键启动

```bash
# API 模式（推荐）
./start.sh api

# UI 模式
./start.sh ui

# MCP 模式
./start.sh mcp
```

---

## 🌐 访问地址

| 模式 | 地址 | 说明 |
|------|------|------|
| Web UI | http://0.0.0.0:8000 | 现代化界面 |
| API 文档 | http://0.0.0.0:8000/docs | Swagger 文档 |
| Gradio UI | http://0.0.0.0:7862 | 原生界面 |
| 健康检查 | http://0.0.0.0:8000/health | 服务状态 |

---

## 📡 API 端点

### 系统管理
```bash
# 健康检查
curl http://localhost:8000/health

# GPU 状态
curl http://localhost:8000/gpu/status

# 手动卸载
curl -X POST http://localhost:8000/gpu/offload

# 完全释放
curl -X POST http://localhost:8000/gpu/release
```

### 音频处理
```bash
# 语音识别
curl -X POST http://localhost:8000/api/asr \
  -F "file=@audio.wav" \
  -F "system_prompt=请记录下你所听到的语音内容。"

# 语音合成
curl -X POST http://localhost:8000/api/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "你好", "prompt_wav": "assets/default_female.wav"}' \
  --output output.wav

# 语音对话
curl -X POST http://localhost:8000/api/chat \
  -F "file=@audio.wav" \
  -F "system_prompt=你是一个友好的助手。"
```

---

## 🎮 GPU 管理

### 状态转换
```
未加载 ──20-30s──→ GPU ──2s──→ CPU ──2-5s──→ GPU
  ↑                                    ↓
  └──────────────超时/手动──────────────┘
```

### 性能指标
- 首次加载：20-30秒
- GPU → CPU：2秒
- CPU → GPU：2-5秒
- 卸载后显存：< 1GB

### 监控命令
```bash
# 实时监控
watch -n 1 nvidia-smi

# 容器内监控
docker exec stepaudio2 nvidia-smi

# 查看日志
docker-compose logs -f | grep GPU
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

### 测试验证
```bash
# 完整测试
./test_all.sh

# API 测试
./test_api.sh

# 手动测试
curl http://localhost:8000/health
```

---

## ⚙️ 配置文件

### .env 核心配置
```bash
MODE=api                    # ui, api, mcp
PORT=8000                   # API 端口
GPU_IDLE_TIMEOUT=600        # 空闲超时（秒）
MODEL_PATH=Step-Audio-2-mini
MAX_NEW_TOKENS=4096
TEMPERATURE=0.7
```

### 修改配置后重启
```bash
docker-compose down
./start.sh
```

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

# 减少 tokens
# 在 .env 中设置: MAX_NEW_TOKENS=2048
```

### 端口冲突
```bash
# 修改 .env
PORT=8001

# 重启
docker-compose down && ./start.sh
```

---

## 📚 文档链接

- [完整部署指南](DEPLOYMENT_GUIDE.md)
- [GPU 管理详解](GPU_MANAGEMENT.md)
- [MCP 使用指南](MCP_GUIDE.md)
- [项目总结](PROJECT_SUMMARY.md)

---

## 🎯 快速测试

```bash
# 1. 启动服务
./start.sh api

# 2. 测试健康检查
curl http://localhost:8000/health

# 3. 测试 GPU 状态
curl http://localhost:8000/gpu/status

# 4. 测试 ASR（如果有测试文件）
curl -X POST http://localhost:8000/api/asr \
  -F "file=@assets/default_female.wav" \
  -F "system_prompt=请记录下你所听到的语音内容。"

# 5. 查看 GPU
nvidia-smi
```

---

## 💡 最佳实践

1. **生产环境**
   - 设置 `GPU_IDLE_TIMEOUT=300`（5分钟）
   - 使用 `MAX_CONCURRENT_REQUESTS=2`
   - 启用日志轮转

2. **开发环境**
   - 设置 `DEBUG=true`
   - 使用 `GPU_IDLE_TIMEOUT=60`（1分钟）
   - 保存所有音频：`SAVE_ALL_AUDIO=true`

3. **多 GPU 环境**
   - 让 `start.sh` 自动选择
   - 或手动指定：`NVIDIA_VISIBLE_DEVICES=1`

---

## 🔥 性能优化

```bash
# GPU 性能模式
nvidia-smi -pm 1

# 减少并发
MAX_CONCURRENT_REQUESTS=2

# 使用贪婪解码
DO_SAMPLE=false

# 减少 tokens
MAX_NEW_TOKENS=2048
```

---

## 📞 获取帮助

```bash
# 查看启动脚本帮助
./start.sh --help

# 查看环境变量说明
cat .env.example

# 查看完整文档
cat DEPLOYMENT_GUIDE.md
```
