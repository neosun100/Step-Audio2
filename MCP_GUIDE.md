# MCP 服务器使用指南

## 什么是 MCP？

Model Context Protocol (MCP) 是一种程序化访问协议，允许 AI 助手（如 Claude Code）直接调用 Step-Audio2 的功能。

## 可用工具

### 1. transcribe_audio
语音识别（ASR）

```python
{
  "audio_path": "/path/to/audio.wav",
  "system_prompt": "请记录下你所听到的语音内容。",
  "max_new_tokens": 256,
  "temperature": 0.1
}
```

### 2. translate_speech
语音翻译

```python
{
  "audio_path": "/path/to/audio.wav",
  "target_language": "中文",
  "max_new_tokens": 256
}
```

### 3. chat_with_audio
对话（音频或文本）

```python
{
  "audio_path": "/path/to/audio.wav",  # 可选
  "text_input": "Hello",  # 可选
  "system_prompt": "You are a helpful assistant.",
  "max_new_tokens": 256
}
```

### 4. get_gpu_status
获取 GPU 状态

```python
{}  # 无参数
```

### 5. offload_gpu
手动卸载 GPU

```python
{}  # 无参数
```

### 6. release_gpu
完全释放内存

```python
{}  # 无参数
```

## 配置 MCP 服务器

### 方法1: Docker 启动
```bash
./start.sh mcp
```

### 方法2: 直接运行
```bash
python mcp_server.py
```

## 客户端配置

在 Claude Code 或其他 MCP 客户端中配置：

```json
{
  "mcpServers": {
    "Step-Audio2": {
      "command": "python",
      "args": ["mcp_server.py"],
      "env": {
        "MODEL_PATH": "Step-Audio-2-mini",
        "GPU_IDLE_TIMEOUT": "600"
      }
    }
  }
}
```

## 使用示例

### Python 客户端
```python
from mcp import ClientSession

async with ClientSession() as session:
    # 语音识别
    result = await session.call_tool("transcribe_audio", {
        "audio_path": "/path/to/audio.wav"
    })
    print(result)

    # 检查 GPU 状态
    status = await session.call_tool("get_gpu_status", {})
    print(status)

    # 卸载 GPU
    await session.call_tool("offload_gpu", {})
```

### Claude Code 使用
```
请使用 Step-Audio2 转录这段音频：/path/to/audio.wav
```

Claude Code 会自动调用 MCP 工具完成任务。

## 与 API 的区别

| 特性 | MCP | API |
|------|-----|-----|
| 访问方式 | 程序化调用 | HTTP 请求 |
| 适用场景 | AI 助手集成 | Web 应用 |
| 认证 | 基于进程 | 可添加 Token |
| 文档 | 类型注解 | Swagger |

## GPU 管理

MCP 和 API 共享同一个 GPU 管理器：
- ✅ 自动懒加载
- ✅ 即用即卸
- ✅ 资源隔离
- ✅ 状态共享

## 最佳实践

1. **主动卸载**: 长时间任务后调用 `offload_gpu`
2. **监控状态**: 定期检查 `get_gpu_status`
3. **错误处理**: 捕获工具调用异常
4. **合理超时**: 设置适当的 `GPU_IDLE_TIMEOUT`

## 故障排查

### MCP 服务器无法启动
```bash
# 检查依赖
pip install fastmcp

# 检查端口占用
lsof -i:8001

# 查看日志
docker-compose logs mcp
```

### 工具调用失败
```bash
# 检查模型路径
ls -la Step-Audio-2-mini/

# 检查 GPU 可用性
nvidia-smi

# 检查权限
chmod +x mcp_server.py
```
