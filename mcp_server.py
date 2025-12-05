"""
Step-Audio2 MCP 服务器
提供 FastMCP 工具接口，支持程序化访问
"""

import os
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional

from fastmcp import FastMCP
from dotenv import load_dotenv

from gpu_manager import get_global_manager
from stepaudio2 import StepAudio2
from token2wav import Token2wav

# 加载环境变量
load_dotenv()

# 配置
MODEL_PATH = os.getenv('MODEL_PATH', 'Step-Audio-2-mini')
GPU_IDLE_TIMEOUT = int(os.getenv('GPU_IDLE_TIMEOUT', '600'))
CACHE_DIR = os.getenv('CACHE_DIR', '/tmp/stepaudio2')
Path(CACHE_DIR).mkdir(parents=True, exist_ok=True)

# 初始化 MCP 服务器
mcp = FastMCP(os.getenv('MCP_SERVER_NAME', 'Step-Audio2'))

# 初始化 GPU 管理器
gpu_manager = get_global_manager(idle_timeout=GPU_IDLE_TIMEOUT)

# 模型加载函数
def load_stepaudio2_model():
    return StepAudio2(MODEL_PATH)

def load_token2wav_model():
    return Token2wav(f"{MODEL_PATH}/token2wav")


@mcp.tool()
def transcribe_audio(
    audio_path: str,
    system_prompt: str = "请记录下你所听到的语音内容。",
    max_new_tokens: int = 256,
    temperature: float = 0.1
) -> Dict[str, Any]:
    """
    语音识别（ASR）

    Args:
        audio_path: 音频文件路径
        system_prompt: 系统提示词
        max_new_tokens: 最大生成token数
        temperature: 温度参数

    Returns:
        识别结果字典
    """
    try:
        model = gpu_manager.get_model(load_stepaudio2_model)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "human", "content": [{"type": "audio", "audio": audio_path}]},
            {"role": "assistant", "content": None}
        ]

        _, text, _ = model(messages, max_new_tokens=max_new_tokens,
                          temperature=temperature, do_sample=True)

        gpu_manager.force_offload()

        return {
            'status': 'success',
            'text': text
        }
    except Exception as e:
        gpu_manager.force_offload()
        return {
            'status': 'error',
            'error': str(e)
        }


@mcp.tool()
def translate_speech(
    audio_path: str,
    target_language: str = "中文",
    max_new_tokens: int = 256,
    temperature: float = 0.1
) -> Dict[str, Any]:
    """
    语音翻译

    Args:
        audio_path: 音频文件路径
        target_language: 目标语言
        max_new_tokens: 最大生成token数
        temperature: 温度参数

    Returns:
        翻译结果字典
    """
    try:
        model = gpu_manager.get_model(load_stepaudio2_model)

        system_prompt = f"请仔细聆听这段语音，然后将其内容翻译成{target_language}。"
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "human", "content": [{"type": "audio", "audio": audio_path}]},
            {"role": "assistant", "content": None}
        ]

        _, text, _ = model(messages, max_new_tokens=max_new_tokens,
                          temperature=temperature, do_sample=True)

        gpu_manager.force_offload()

        return {
            'status': 'success',
            'translated_text': text
        }
    except Exception as e:
        gpu_manager.force_offload()
        return {
            'status': 'error',
            'error': str(e)
        }


@mcp.tool()
def chat_with_audio(
    audio_path: Optional[str] = None,
    text_input: Optional[str] = None,
    system_prompt: str = "You are a helpful assistant.",
    max_new_tokens: int = 256,
    temperature: float = 0.7,
    top_p: float = 0.9
) -> Dict[str, Any]:
    """
    对话（支持音频或文本输入）

    Args:
        audio_path: 音频文件路径（可选）
        text_input: 文本输入（可选）
        system_prompt: 系统提示词
        max_new_tokens: 最大生成token数
        temperature: 温度参数
        top_p: Top-p采样参数

    Returns:
        对话结果字典
    """
    try:
        if not audio_path and not text_input:
            return {
                'status': 'error',
                'error': 'Either audio_path or text_input must be provided'
            }

        model = gpu_manager.get_model(load_stepaudio2_model)

        # 构建消息
        messages = [{"role": "system", "content": system_prompt}]

        if audio_path:
            messages.append({
                "role": "human",
                "content": [{"type": "audio", "audio": audio_path}]
            })
        else:
            messages.append({"role": "human", "content": text_input})

        messages.append({"role": "assistant", "content": None})

        _, text, _ = model(messages, max_new_tokens=max_new_tokens,
                          temperature=temperature, top_p=top_p,
                          do_sample=True)

        gpu_manager.force_offload()

        return {
            'status': 'success',
            'response': text
        }
    except Exception as e:
        gpu_manager.force_offload()
        return {
            'status': 'error',
            'error': str(e)
        }


@mcp.tool()
def get_gpu_status() -> Dict[str, Any]:
    """
    获取 GPU 状态

    Returns:
        GPU 管理器状态
    """
    return gpu_manager.get_status()


@mcp.tool()
def offload_gpu() -> Dict[str, str]:
    """
    手动卸载 GPU 显存

    Returns:
        操作结果
    """
    try:
        gpu_manager.force_offload()
        return {'status': 'offloaded', 'message': 'Models offloaded to CPU'}
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


@mcp.tool()
def release_gpu() -> Dict[str, str]:
    """
    完全释放 GPU 和 CPU 内存

    Returns:
        操作结果
    """
    try:
        gpu_manager.force_release()
        return {'status': 'released', 'message': 'All models released from memory'}
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


if __name__ == "__main__":
    print("=" * 60)
    print("Step-Audio2 MCP 服务器启动")
    print("=" * 60)
    print(f"模型路径: {MODEL_PATH}")
    print(f"GPU 空闲超时: {GPU_IDLE_TIMEOUT}秒")
    print("=" * 60)

    mcp.run()
