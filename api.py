"""
Step-Audio2 RESTful API 服务
集成 GPU 智能管理 + Swagger 文档 + HTML UI
"""

import os
import io
import json
import time
import tempfile
import traceback
from pathlib import Path
from typing import Optional, Dict, Any

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from flasgger import Swagger, swag_from
from dotenv import load_dotenv

from gpu_manager import get_global_manager
from stepaudio2 import StepAudio2
from token2wav import Token2wav

# 加载环境变量
load_dotenv()

# 初始化 Flask 应用
app = Flask(__name__)

# CORS 配置
if os.getenv('ENABLE_CORS', 'true').lower() == 'true':
    CORS(app)

# Swagger 配置
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec',
            "route": '/apispec.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Step-Audio2 API",
        "description": "音频理解和语音对话 API - 支持 GPU 智能管理",
        "version": "1.0.0",
        "contact": {
            "name": "Step-Audio2",
            "url": "https://github.com/stepfun-ai/Step-Audio2"
        }
    },
    "host": f"0.0.0.0:{os.getenv('PORT', '8000')}",
    "basePath": "/",
    "schemes": ["http"],
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)

# 全局配置
MODEL_PATH = os.getenv('MODEL_PATH', 'Step-Audio-2-mini')
GPU_IDLE_TIMEOUT = int(os.getenv('GPU_IDLE_TIMEOUT', '600'))
CACHE_DIR = os.getenv('CACHE_DIR', '/tmp/stepaudio2')
Path(CACHE_DIR).mkdir(parents=True, exist_ok=True)

# 初始化 GPU 管理器
gpu_manager = get_global_manager(idle_timeout=GPU_IDLE_TIMEOUT)

# 模型加载函数
def load_stepaudio2_model():
    """加载主模型"""
    return StepAudio2(MODEL_PATH)

def load_token2wav_model():
    """加载 Token2wav 模型"""
    return Token2wav(f"{MODEL_PATH}/token2wav")


# ============================================
# API 端点
# ============================================

@app.route('/health', methods=['GET'])
def health():
    """
    健康检查
    ---
    tags:
      - System
    responses:
      200:
        description: 服务健康状态
        schema:
          properties:
            status:
              type: string
              example: healthy
            timestamp:
              type: number
              example: 1609459200.0
    """
    return jsonify({
        'status': 'healthy',
        'timestamp': time.time()
    })


@app.route('/gpu/status', methods=['GET'])
def gpu_status():
    """
    GPU 状态
    ---
    tags:
      - GPU Management
    responses:
      200:
        description: GPU 管理器状态
        schema:
          properties:
            model_location:
              type: string
              example: cpu
            token2wav_location:
              type: string
              example: unloaded
            idle_time_seconds:
              type: number
              example: 125.3
            gpu_memory_allocated_gb:
              type: number
              example: 5.42
    """
    try:
        status = gpu_manager.get_status()
        return jsonify(status)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gpu/offload', methods=['POST'])
def gpu_offload():
    """
    手动卸载 GPU
    将模型从 GPU 转移到 CPU，释放显存
    ---
    tags:
      - GPU Management
    responses:
      200:
        description: 卸载成功
        schema:
          properties:
            status:
              type: string
              example: offloaded
            message:
              type: string
              example: Models offloaded to CPU
    """
    try:
        gpu_manager.force_offload()
        return jsonify({
            'status': 'offloaded',
            'message': 'Models offloaded to CPU'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gpu/release', methods=['POST'])
def gpu_release():
    """
    完全释放 GPU
    清空 GPU 和 CPU 缓存
    ---
    tags:
      - GPU Management
    responses:
      200:
        description: 释放成功
        schema:
          properties:
            status:
              type: string
              example: released
            message:
              type: string
              example: All models released from memory
    """
    try:
        gpu_manager.force_release()
        return jsonify({
            'status': 'released',
            'message': 'All models released from memory'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/transcribe', methods=['POST'])
def transcribe():
    """
    语音识别 (ASR)
    ---
    tags:
      - Audio Processing
    consumes:
      - multipart/form-data
    parameters:
      - name: audio
        in: formData
        type: file
        required: true
        description: 音频文件 (.wav)
      - name: system_prompt
        in: formData
        type: string
        required: false
        description: 系统提示词
        default: "请记录下你所听到的语音内容。"
      - name: max_new_tokens
        in: formData
        type: integer
        required: false
        description: 最大生成 token 数
        default: 256
      - name: temperature
        in: formData
        type: number
        required: false
        description: 温度参数
        default: 0.1
      - name: do_sample
        in: formData
        type: boolean
        required: false
        description: 是否采样
        default: true
    responses:
      200:
        description: 识别成功
        schema:
          properties:
            text:
              type: string
              example: "这是识别的文本内容"
            processing_time:
              type: number
              example: 1.23
    """
    try:
        # 获取参数
        audio_file = request.files.get('audio')
        system_prompt = request.form.get('system_prompt', '请记录下你所听到的语音内容。')
        max_new_tokens = int(request.form.get('max_new_tokens', 256))
        temperature = float(request.form.get('temperature', 0.1))
        do_sample = request.form.get('do_sample', 'true').lower() == 'true'

        if not audio_file:
            return jsonify({'error': 'No audio file provided'}), 400

        # 保存临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav', dir=CACHE_DIR) as tmp:
            audio_file.save(tmp.name)
            audio_path = tmp.name

        # 处理请求
        start_time = time.time()

        # 获取模型（懒加载）
        model = gpu_manager.get_model(load_stepaudio2_model)

        # 构建消息
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "human", "content": [{"type": "audio", "audio": audio_path}]},
            {"role": "assistant", "content": None}
        ]

        # 生成
        _, text, _ = model(messages, max_new_tokens=max_new_tokens,
                          temperature=temperature, do_sample=do_sample)

        # 立即卸载
        gpu_manager.force_offload()

        processing_time = time.time() - start_time

        # 清理临时文件
        os.unlink(audio_path)

        return jsonify({
            'text': text,
            'processing_time': processing_time
        })

    except Exception as e:
        gpu_manager.force_offload()
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()}), 500


@app.route('/api/translate', methods=['POST'])
def translate():
    """
    语音翻译 (S2TT)
    ---
    tags:
      - Audio Processing
    consumes:
      - multipart/form-data
    parameters:
      - name: audio
        in: formData
        type: file
        required: true
        description: 音频文件 (.wav)
      - name: target_language
        in: formData
        type: string
        required: false
        description: 目标语言 (中文/English)
        default: "中文"
      - name: max_new_tokens
        in: formData
        type: integer
        required: false
        default: 256
      - name: temperature
        in: formData
        type: number
        required: false
        default: 0.1
    responses:
      200:
        description: 翻译成功
        schema:
          properties:
            translated_text:
              type: string
              example: "这是翻译后的文本"
            processing_time:
              type: number
              example: 1.45
    """
    try:
        audio_file = request.files.get('audio')
        target_language = request.form.get('target_language', '中文')
        max_new_tokens = int(request.form.get('max_new_tokens', 256))
        temperature = float(request.form.get('temperature', 0.1))

        if not audio_file:
            return jsonify({'error': 'No audio file provided'}), 400

        # 保存临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav', dir=CACHE_DIR) as tmp:
            audio_file.save(tmp.name)
            audio_path = tmp.name

        start_time = time.time()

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
        processing_time = time.time() - start_time
        os.unlink(audio_path)

        return jsonify({
            'translated_text': text,
            'processing_time': processing_time
        })

    except Exception as e:
        gpu_manager.force_offload()
        return jsonify({'error': str(e)}), 500


@app.route('/api/speech-to-speech', methods=['POST'])
def speech_to_speech():
    """
    语音对话 (S2ST)
    ---
    tags:
      - Audio Processing
    consumes:
      - multipart/form-data
    parameters:
      - name: audio
        in: formData
        type: file
        required: true
        description: 输入音频文件
      - name: system_prompt
        in: formData
        type: string
        required: false
        description: 系统提示词
        default: "You are a helpful assistant."
      - name: prompt_wav
        in: formData
        type: string
        required: false
        description: 提示音频路径
        default: "assets/default_female.wav"
      - name: max_new_tokens
        in: formData
        type: integer
        required: false
        default: 4096
      - name: temperature
        in: formData
        type: number
        required: false
        default: 0.7
    responses:
      200:
        description: 处理成功
        content:
          audio/wav:
            schema:
              type: string
              format: binary
    """
    try:
        audio_file = request.files.get('audio')
        system_prompt = request.form.get('system_prompt', 'You are a helpful assistant.')
        prompt_wav = request.form.get('prompt_wav', 'assets/default_female.wav')
        max_new_tokens = int(request.form.get('max_new_tokens', 4096))
        temperature = float(request.form.get('temperature', 0.7))

        if not audio_file:
            return jsonify({'error': 'No audio file provided'}), 400

        # 保存输入音频
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav', dir=CACHE_DIR) as tmp:
            audio_file.save(tmp.name)
            audio_path = tmp.name

        # 获取模型
        model = gpu_manager.get_model(load_stepaudio2_model)
        token2wav = gpu_manager.get_token2wav(load_token2wav_model)

        # 构建消息
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "human", "content": [{"type": "audio", "audio": audio_path}]},
            {"role": "assistant", "content": "<tts_start>", "eot": False}
        ]

        # 生成
        tokens, text, audio_tokens = model(messages, max_new_tokens=max_new_tokens,
                                           temperature=temperature, do_sample=True)

        # 过滤音频 tokens
        audio_tokens = [x for x in audio_tokens if x < 6561]

        # 生成音频
        audio_bytes = token2wav(audio_tokens, prompt_wav=prompt_wav)

        # 立即卸载
        gpu_manager.force_offload()

        # 清理临时文件
        os.unlink(audio_path)

        # 返回音频
        return send_file(
            io.BytesIO(audio_bytes),
            mimetype='audio/wav',
            as_attachment=True,
            download_name='response.wav'
        )

    except Exception as e:
        gpu_manager.force_offload()
        return jsonify({'error': str(e)}), 500


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    对话接口（支持文本和音频输入）
    ---
    tags:
      - Conversation
    consumes:
      - application/json
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - messages
          properties:
            messages:
              type: array
              description: 对话历史
              items:
                type: object
                properties:
                  role:
                    type: string
                    enum: [system, human, assistant]
                  content:
                    oneOf:
                      - type: string
                      - type: array
            max_new_tokens:
              type: integer
              default: 256
            temperature:
              type: number
              default: 0.7
            top_p:
              type: number
              default: 0.9
            repetition_penalty:
              type: number
              default: 1.05
            do_sample:
              type: boolean
              default: true
    responses:
      200:
        description: 对话成功
        schema:
          properties:
            response:
              type: string
            processing_time:
              type: number
    """
    try:
        data = request.get_json()
        messages = data.get('messages', [])
        max_new_tokens = data.get('max_new_tokens', 256)
        temperature = data.get('temperature', 0.7)
        top_p = data.get('top_p', 0.9)
        repetition_penalty = data.get('repetition_penalty', 1.05)
        do_sample = data.get('do_sample', True)

        if not messages:
            return jsonify({'error': 'No messages provided'}), 400

        start_time = time.time()

        model = gpu_manager.get_model(load_stepaudio2_model)

        _, text, _ = model(messages, max_new_tokens=max_new_tokens,
                          temperature=temperature, top_p=top_p,
                          repetition_penalty=repetition_penalty,
                          do_sample=do_sample)

        gpu_manager.force_offload()
        processing_time = time.time() - start_time

        return jsonify({
            'response': text,
            'processing_time': processing_time
        })

    except Exception as e:
        gpu_manager.force_offload()
        return jsonify({'error': str(e)}), 500


# ============================================
# HTML UI 路由
# ============================================

@app.route('/', methods=['GET'])
def index():
    """
    HTML UI 界面
    """
    return send_file('ui_template.html')


@app.route('/output/<path:filename>', methods=['GET'])
def serve_output(filename):
    """
    提供输出文件访问
    """
    return send_from_directory('output', filename)


# ============================================
# 启动服务
# ============================================

if __name__ == '__main__':
    PORT = int(os.getenv('PORT', 8000))
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'

    print("=" * 60)
    print("Step-Audio2 API 服务启动")
    print("=" * 60)
    print(f"Web UI: http://0.0.0.0:{PORT}")
    print(f"API 地址: http://0.0.0.0:{PORT}/api")
    print(f"Swagger 文档: http://0.0.0.0:{PORT}/docs")
    print(f"模型路径: {MODEL_PATH}")
    print(f"GPU 空闲超时: {GPU_IDLE_TIMEOUT}秒")
    print("=" * 60)

    app.run(host='0.0.0.0', port=PORT, debug=DEBUG, threaded=True)
