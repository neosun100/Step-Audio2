"""
GPU 资源管理器
实现懒加载 + 即用即卸的 GPU 显存智能管理

状态转换流程:
未加载 ──首次请求(20-30s)──→ GPU ──任务完成(2s)──→ CPU ──新请求(2-5s)──→ GPU
  ↑                                                      ↓
  └────────────────────超时/手动释放(1s)─────────────────┘
"""

import gc
import time
import threading
import logging
from typing import Callable, Optional, Dict, Any

import torch

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [GPU-Manager] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class GPUResourceManager:
    """
    GPU 资源管理器

    功能:
    - 懒加载: 首次使用时才加载模型
    - CPU 缓存: 任务完成后快速转移到 CPU
    - 自动卸载: 空闲超时后自动释放
    - 手动控制: 支持手动卸载和释放
    """

    def __init__(self, idle_timeout: int = 60):
        """
        Args:
            idle_timeout: 空闲超时时间（秒），超过此时间自动将模型从 CPU 释放
        """
        self.idle_timeout = idle_timeout
        self.lock = threading.Lock()
        self.monitor_thread: Optional[threading.Thread] = None
        self.running = False

        # 模型状态: None(未加载), 'gpu', 'cpu'
        self.model_location: Optional[str] = None
        self.model_on_gpu = None
        self.model_on_cpu = None
        self.model_name = "StepAudio2"

        # Token2wav 状态
        self.token2wav_location: Optional[str] = None
        self.token2wav_on_gpu = None
        self.token2wav_on_cpu = None

        # 加载函数缓存
        self.load_func: Optional[Callable] = None
        self.token2wav_load_func: Optional[Callable] = None

        # 时间戳
        self.last_use_time = time.time()
        self.model_load_time = 0
        self.token2wav_load_time = 0

        logger.info(f"GPU 资源管理器已初始化，空闲超时: {idle_timeout}秒")

    def start_monitor(self):
        """启动监控线程"""
        if not self.running:
            self.running = True
            self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()
            logger.info("监控线程已启动")

    def stop_monitor(self):
        """停止监控线程"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
            logger.info("监控线程已停止")

    def _monitor_loop(self):
        """监控循环：检查空闲时间并自动释放资源"""
        while self.running:
            time.sleep(30)  # 每30秒检查一次

            with self.lock:
                idle_time = time.time() - self.last_use_time

                # 如果模型在 CPU 上且空闲时间超过阈值，完全释放
                if self.model_location == 'cpu' and idle_time > self.idle_timeout:
                    logger.info(f"模型在 CPU 上空闲 {idle_time:.1f}秒，自动释放内存")
                    self._force_release_internal()

                # Token2wav 同样处理
                if self.token2wav_location == 'cpu' and idle_time > self.idle_timeout:
                    logger.info(f"Token2wav 在 CPU 上空闲 {idle_time:.1f}秒，自动释放内存")
                    self._force_release_token2wav_internal()

    def get_model(self, load_func: Callable[[], Any]) -> Any:
        """
        获取主模型（懒加载）

        Args:
            load_func: 模型加载函数，返回模型实例

        Returns:
            模型实例（在 GPU 上）
        """
        with self.lock:
            self.last_use_time = time.time()
            self.load_func = load_func

            # 情况1: 模型已在 GPU 上
            if self.model_location == 'gpu':
                logger.debug("模型已在 GPU 上，直接返回")
                return self.model_on_gpu

            # 情况2: 模型在 CPU 上，快速转移到 GPU
            if self.model_location == 'cpu':
                logger.info("从 CPU 转移模型到 GPU...")
                start_time = time.time()
                self.model_on_gpu = self._move_model_to_gpu(self.model_on_cpu)
                self.model_on_cpu = None
                self.model_location = 'gpu'
                elapsed = time.time() - start_time
                logger.info(f"✓ 模型已转移到 GPU（耗时 {elapsed:.2f}秒）")
                return self.model_on_gpu

            # 情况3: 首次加载，从磁盘加载到 GPU
            logger.info(f"首次加载 {self.model_name}...")
            start_time = time.time()
            self.model_on_gpu = load_func()
            self.model_location = 'gpu'
            elapsed = time.time() - start_time
            self.model_load_time = elapsed
            logger.info(f"✓ {self.model_name} 已加载到 GPU（耗时 {elapsed:.2f}秒）")
            self._log_gpu_memory()
            return self.model_on_gpu

    def get_token2wav(self, load_func: Callable[[], Any]) -> Any:
        """
        获取 Token2wav 模型（懒加载）

        Args:
            load_func: Token2wav 加载函数

        Returns:
            Token2wav 实例（在 GPU 上）
        """
        with self.lock:
            self.last_use_time = time.time()
            self.token2wav_load_func = load_func

            # 情况1: 已在 GPU 上
            if self.token2wav_location == 'gpu':
                logger.debug("Token2wav 已在 GPU 上，直接返回")
                return self.token2wav_on_gpu

            # 情况2: 在 CPU 上，转移到 GPU
            if self.token2wav_location == 'cpu':
                logger.info("从 CPU 转移 Token2wav 到 GPU...")
                start_time = time.time()
                self.token2wav_on_gpu = self._move_token2wav_to_gpu(self.token2wav_on_cpu)
                self.token2wav_on_cpu = None
                self.token2wav_location = 'gpu'
                elapsed = time.time() - start_time
                logger.info(f"✓ Token2wav 已转移到 GPU（耗时 {elapsed:.2f}秒）")
                return self.token2wav_on_gpu

            # 情况3: 首次加载
            logger.info("首次加载 Token2wav...")
            start_time = time.time()
            self.token2wav_on_gpu = load_func()
            self.token2wav_location = 'gpu'
            elapsed = time.time() - start_time
            self.token2wav_load_time = elapsed
            logger.info(f"✓ Token2wav 已加载到 GPU（耗时 {elapsed:.2f}秒）")
            self._log_gpu_memory()
            return self.token2wav_on_gpu

    def force_offload(self):
        """
        立即卸载：将模型从 GPU 转移到 CPU
        任务完成后应立即调用此方法以释放显存
        """
        with self.lock:
            self._force_offload_internal()

    def _force_offload_internal(self):
        """内部卸载方法（不加锁）"""
        offloaded = False

        # 卸载主模型
        if self.model_location == 'gpu':
            logger.info("将主模型从 GPU 卸载到 CPU...")
            start_time = time.time()
            self.model_on_cpu = self._move_model_to_cpu(self.model_on_gpu)
            self.model_on_gpu = None
            self.model_location = 'cpu'
            elapsed = time.time() - start_time
            logger.info(f"✓ 主模型已卸载到 CPU（耗时 {elapsed:.2f}秒）")
            offloaded = True

        # 卸载 Token2wav
        if self.token2wav_location == 'gpu':
            logger.info("将 Token2wav 从 GPU 卸载到 CPU...")
            start_time = time.time()
            self.token2wav_on_cpu = self._move_token2wav_to_cpu(self.token2wav_on_gpu)
            self.token2wav_on_gpu = None
            self.token2wav_location = 'cpu'
            elapsed = time.time() - start_time
            logger.info(f"✓ Token2wav 已卸载到 CPU（耗时 {elapsed:.2f}秒）")
            offloaded = True

        if offloaded:
            self._cleanup_gpu()
            self._log_gpu_memory()

    def force_release(self):
        """
        完全释放：清空 GPU 和 CPU 缓存
        长期不用时可调用此方法完全释放内存
        """
        with self.lock:
            self._force_release_internal()

    def _force_release_internal(self):
        """内部释放方法（不加锁）"""
        released = False

        if self.model_location is not None:
            logger.info("完全释放主模型...")
            self.model_on_gpu = None
            self.model_on_cpu = None
            self.model_location = None
            released = True

        if released:
            self._cleanup_gpu()
            logger.info("✓ 主模型已完全释放")
            self._log_gpu_memory()

    def _force_release_token2wav_internal(self):
        """内部释放 Token2wav 方法（不加锁）"""
        if self.token2wav_location is not None:
            logger.info("完全释放 Token2wav...")
            self.token2wav_on_gpu = None
            self.token2wav_on_cpu = None
            self.token2wav_location = None
            self._cleanup_gpu()
            logger.info("✓ Token2wav 已完全释放")
            self._log_gpu_memory()

    def _move_model_to_cpu(self, model):
        """将模型移动到 CPU"""
        if model is None:
            return None

        # StepAudio2 模型包含 llm 和 llm_tokenizer
        cpu_model = type(model).__new__(type(model))
        cpu_model.__dict__.update(model.__dict__)

        # 移动 LLM 到 CPU
        if hasattr(model, 'llm'):
            cpu_model.llm = model.llm.cpu()

        return cpu_model

    def _move_model_to_gpu(self, model):
        """将模型移动到 GPU"""
        if model is None:
            return None

        gpu_model = type(model).__new__(type(model))
        gpu_model.__dict__.update(model.__dict__)

        # 移动 LLM 到 GPU
        if hasattr(model, 'llm'):
            gpu_model.llm = model.llm.cuda()

        return gpu_model

    def _move_token2wav_to_cpu(self, token2wav):
        """将 Token2wav 移动到 CPU"""
        if token2wav is None:
            return None

        cpu_t2w = type(token2wav).__new__(type(token2wav))
        cpu_t2w.__dict__.update(token2wav.__dict__)

        # 移动各个子模型到 CPU
        if hasattr(token2wav, 'audio_tokenizer'):
            cpu_t2w.audio_tokenizer = token2wav.audio_tokenizer.cpu()
        if hasattr(token2wav, 'flow'):
            cpu_t2w.flow = token2wav.flow.cpu()
        if hasattr(token2wav, 'hift'):
            cpu_t2w.hift = token2wav.hift.cpu()

        return cpu_t2w

    def _move_token2wav_to_gpu(self, token2wav):
        """将 Token2wav 移动到 GPU"""
        if token2wav is None:
            return None

        gpu_t2w = type(token2wav).__new__(type(token2wav))
        gpu_t2w.__dict__.update(token2wav.__dict__)

        # 移动各个子模型到 GPU
        if hasattr(token2wav, 'audio_tokenizer'):
            gpu_t2w.audio_tokenizer = token2wav.audio_tokenizer.cuda()
        if hasattr(token2wav, 'flow'):
            gpu_t2w.flow = token2wav.flow.cuda()
        if hasattr(token2wav, 'hift'):
            gpu_t2w.hift = token2wav.hift.cuda()

        return gpu_t2w

    def _cleanup_gpu(self):
        """清理 GPU 缓存"""
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.synchronize()

    def _log_gpu_memory(self):
        """记录 GPU 显存使用情况"""
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated() / 1024**3
            reserved = torch.cuda.memory_reserved() / 1024**3
            logger.info(f"GPU 显存: {allocated:.2f}GB 已分配, {reserved:.2f}GB 已保留")

    def get_status(self) -> Dict[str, Any]:
        """
        获取 GPU 管理器状态

        Returns:
            状态字典
        """
        with self.lock:
            idle_time = time.time() - self.last_use_time

            status = {
                'model_location': self.model_location or 'unloaded',
                'token2wav_location': self.token2wav_location or 'unloaded',
                'idle_time_seconds': round(idle_time, 1),
                'idle_timeout_seconds': self.idle_timeout,
                'model_load_time_seconds': round(self.model_load_time, 2),
                'token2wav_load_time_seconds': round(self.token2wav_load_time, 2),
            }

            # GPU 显存信息
            if torch.cuda.is_available():
                status['gpu_memory_allocated_gb'] = round(
                    torch.cuda.memory_allocated() / 1024**3, 2
                )
                status['gpu_memory_reserved_gb'] = round(
                    torch.cuda.memory_reserved() / 1024**3, 2
                )

            return status


# 全局单例
_global_manager: Optional[GPUResourceManager] = None


def get_global_manager(idle_timeout: int = 60) -> GPUResourceManager:
    """
    获取全局 GPU 管理器单例

    Args:
        idle_timeout: 空闲超时时间（秒）

    Returns:
        全局 GPU 管理器实例
    """
    global _global_manager
    if _global_manager is None:
        _global_manager = GPUResourceManager(idle_timeout=idle_timeout)
        _global_manager.start_monitor()
    return _global_manager


if __name__ == '__main__':
    # 测试代码
    manager = GPUResourceManager(idle_timeout=10)
    manager.start_monitor()

    print("测试 GPU 资源管理器...")
    print(f"初始状态: {manager.get_status()}")

    # 模拟加载
    def dummy_load_model():
        class DummyModel:
            def __init__(self):
                self.llm = torch.nn.Linear(100, 100).cuda()
        return DummyModel()

    # 测试懒加载
    print("\n1. 首次加载模型...")
    model = manager.get_model(dummy_load_model)
    print(f"状态: {manager.get_status()}")

    # 测试卸载
    print("\n2. 卸载模型到 CPU...")
    manager.force_offload()
    print(f"状态: {manager.get_status()}")

    # 测试快速恢复
    print("\n3. 从 CPU 恢复到 GPU...")
    model = manager.get_model(dummy_load_model)
    print(f"状态: {manager.get_status()}")

    # 测试完全释放
    print("\n4. 完全释放...")
    manager.force_release()
    print(f"状态: {manager.get_status()}")

    manager.stop_monitor()
    print("\n测试完成！")
