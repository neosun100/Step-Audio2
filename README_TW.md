# Step-Audio 2

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<div align="center">
  <img src="assets/logo.png" height=100>
</div>

## 📖 專案簡介

Step-Audio 2 是一個端到端的多模態大語言模型，專為工業級音訊理解和語音對話設計，具備**智慧 GPU 顯存管理**和**生產就緒的 Docker 部署**能力。

## ✨ 核心特性

- 🎯 **高級音訊理解**：業界領先的 ASR、音訊推理和副語言資訊分析
- 🗣️ **智慧語音對話**：自然且符合上下文的互動體驗
- ⚡ **智慧 GPU 管理**：懶載入 + 即用即卸 + 快速恢復（空閒時顯存 < 1GB）
- 🐳 **生產就緒**：一鍵 Docker 部署，自動選擇 GPU
- 🌐 **三種存取模式**：現代化 Web UI + RESTful API + MCP 工具

## 🚀 快速開始

```bash
# 1. 克隆倉庫
git clone https://github.com/neosun100/Step-Audio2.git
cd Step-Audio2

# 2. 下載模型
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini

# 3. 啟動服務
./start.sh api
```

### 存取服務

- **Web UI**: http://0.0.0.0:8000
- **API 文件**: http://0.0.0.0:8000/docs

詳細文件請參考 [README_CN.md](README_CN.md)（簡體中文）或 [README.md](README.md)（英文）。

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Step-Audio2&type=Date)](https://star-history.com/#neosun100/Step-Audio2&Date)

## 📱 關注我們

![公眾號](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
