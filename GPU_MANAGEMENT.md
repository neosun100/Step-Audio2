# GPU 显存智能管理文档

## 核心设计

Step-Audio2 实现了**懒加载 + 即用即卸**的 GPU 显存管理策略，确保多 GPU 环境下的资源高效利用。

## 状态转换

```
未加载 ──首次(20-30s)──→ GPU ──完成(2s)──→ CPU ──请求(2-5s)──→ GPU
  ↑                                              ↓
  └──────────────超时/手动(1s)───────────────────┘
```

## 工作原理

### 1. 懒加载（Lazy Loading）
- **首次请求**: 从磁盘加载模型到 GPU（20-30秒）
- **后续请求**:
  - 已在 GPU → 直接使用（0秒）
  - 在 CPU → 快速转移（2-5秒）

### 2. 即用即卸（Immediate Offload）
- **任务完成后**: 立即将模型转移到 CPU
- **显存释放**: 从 10GB+ 降至 <1GB
- **下次使用**: 2-5秒快速恢复

### 3. 自动超时释放
- **空闲检测**: 每30秒检查一次
- **超时释放**: 超过阈值（默认10分钟）完全释放
- **内存优化**: CPU 和 GPU 内存全部清空

## API 接口

### GPU 状态查询
```bash
GET /gpu/status
```

返回示例：
```json
{
  "model_location": "cpu",
  "token2wav_location": "gpu",
  "idle_time_seconds": 125.3,
  "gpu_memory_allocated_gb": 2.15
}
```

### 手动卸载
```bash
POST /gpu/offload
```

### 完全释放
```bash
POST /gpu/release
```

## 配置参数

在 `.env` 文件中配置：

```bash
# GPU 空闲超时（秒）
GPU_IDLE_TIMEOUT=600  # 10分钟

# 推荐值
# - 单用户: 300-600 (5-10分钟)
# - 多用户: 60-300 (1-5分钟)
# - 高频使用: 不设置自动释放
```

## 使用建议

### 单用户场景
```python
# 1. 获取模型（懒加载）
model = gpu_manager.get_model(load_func)

# 2. 处理任务
result = model.process(input)

# 3. 立即卸载
gpu_manager.force_offload()
```

### 多用户场景
- 设置较短的超时时间（1-3分钟）
- 使用队列管理并发请求
- 监控 GPU 显存占用

### 长时间不用
```python
# 完全释放内存
gpu_manager.force_release()
```

## 性能指标

| 操作 | 首次加载 | CPU→GPU | GPU→CPU | 完全释放 |
|------|---------|---------|---------|----------|
| 时间 | 20-30s  | 2-5s    | 2s      | 1s       |
| 显存 | 10GB+   | 10GB+   | <1GB    | 0GB      |

## 监控

### 实时监控
```bash
watch -n 1 nvidia-smi
```

### 日志查看
```bash
docker-compose logs -f | grep GPU-Manager
```

### 状态检查
```bash
curl http://localhost:8000/gpu/status | jq .
```

## 常见问题

### Q: 为什么不直接卸载到磁盘？
**A**: CPU 缓存可以实现 2-5秒快速恢复，大幅提升用户体验。

### Q: 多个请求同时到达怎么办？
**A**: 使用锁机制确保串行处理，避免资源冲突。

### Q: 如何调优超时时间？
**A**:
- 使用频率高 → 增大超时
- 显存紧张 → 减小超时
- 多用户 → 减小超时

## 最佳实践

1. ✅ **任务完成立即卸载**: `gpu_manager.force_offload()`
2. ✅ **异常处理也要卸载**: try-finally 确保释放
3. ✅ **监控显存占用**: 定期检查 GPU 状态
4. ✅ **合理设置超时**: 根据使用场景调整
5. ❌ **避免频繁完全释放**: 会增加加载时间
