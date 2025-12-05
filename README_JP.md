# Step-Audio 2

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<div align="center">
  <img src="assets/logo.png" height=100>
</div>

## 📖 プロジェクト概要

Step-Audio 2は、産業レベルの音声理解と音声会話のためのエンドツーエンドのマルチモーダル大規模言語モデルで、**インテリジェントGPUメモリ管理**と**本番環境対応のDocker展開**を特徴としています。

## ✨ 主な機能

- 🎯 **高度な音声理解**：最先端のASR、音声推論、パラ言語情報分析
- 🗣️ **インテリジェント音声会話**：自然で文脈に適した対話
- ⚡ **スマートGPU管理**：遅延読み込み + 即時オフロード + 高速復元（アイドル時 < 1GB VRAM）
- 🐳 **本番環境対応**：ワンコマンドDocker展開、自動GPU選択
- 🌐 **3つのアクセスモード**：モダンWeb UI + RESTful API + MCPツール

## 🚀 クイックスタート

```bash
# 1. リポジトリをクローン
git clone https://github.com/neosun100/Step-Audio2.git
cd Step-Audio2

# 2. モデルをダウンロード
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-2-mini

# 3. サービスを起動
./start.sh api
```

### サービスへのアクセス

- **Web UI**: http://0.0.0.0:8000
- **APIドキュメント**: http://0.0.0.0:8000/docs

詳細なドキュメントは [README_CN.md](README_CN.md)（簡体字中国語）または [README.md](README.md)（英語）をご参照ください。

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Step-Audio2&type=Date)](https://star-history.com/#neosun100/Step-Audio2&Date)

## 📱 フォローする

![公众号](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
