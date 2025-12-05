#!/usr/bin/env python3
"""
Step-Audio2 统一服务入口
根据 MODE 环境变量启动不同服务
"""

import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

MODE = os.getenv('MODE', 'api').lower()

print("=" * 60)
print("Step-Audio2 服务启动")
print("=" * 60)
print(f"模式: {MODE}")
print("=" * 60)

if MODE == 'ui':
    # 启动 UI 界面
    print("启动 Gradio UI...")
    os.system("python3 web_demo.py")

elif MODE == 'api':
    # 启动 API 服务
    print("启动 API 服务...")
    os.system("python3 api.py")

elif MODE == 'mcp':
    # 启动 MCP 服务器
    print("启动 MCP 服务器...")
    os.system("python3 mcp_server.py")

else:
    print(f"错误: 未知的模式 '{MODE}'")
    print("支持的模式: ui, api, mcp")
    sys.exit(1)
