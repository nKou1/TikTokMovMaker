# TikTokMovMaker

生成AIを使ってTikTok動画を段階的に自動生成するためのプロジェクト（フェーズ1/3対応）。

## プロジェクト概要
- 目的: GPT-4oでTikTok動画の企画スクリプトをMarkdown形式で生成し、解析・実行補助を行う。
- 言語/環境: Python 3.13.5（仮想環境推奨）
- 現在の状態:
  - フェーズ1: スクリプト生成・解析・Soraプロンプト出力 完了
  - フェーズ3（一部）: ffmpegを用いた動画結合に対応（手動配置した動画を結合）
  - フェーズ2: Soraモックエージェントを用意（実運用APIは未実装）

## ディレクトリ構成
```
TikTokMovMaker/
├── agents/
│   ├── __init__.py
│   ├── content_generator.py
│   ├── md_parser.py
│   ├── sora_agent.py
│   └── video_composer.py
├── config/
│   ├── __init__.py
│   └── settings.py
├── outputs/
│   ├── scripts/
│   ├── scenes/
│   └── final/
├── templates/
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## セットアップ
```bash
# 仮想環境作成
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 依存関係
pip install -r requirements.txt

# .env 設定
cp .env.example .env
# .env を開き、OPENAI_API_KEY を設定
```

## 使い方

### フェーズ1: スクリプト生成・解析
```bash
# 例: 美味しいラーメンの作り方
python main.py "美味しいラーメンの作り方"
```
- 実行結果:
  - 生成されたMarkdownスクリプトがコンソールに表示されます。
  - outputs/scripts/ に保存されます。
  - スクリプトを解析し、各シーンのSoraプロンプトを整形して出力します。
  - 手動でChatGPT Soraにプロンプトを入力し、生成された動画を outputs/scenes/scene_XX.mp4 として保存してください。

既存スクリプトを使う場合:
```bash
python main.py "任意のテーマ" --script path/to/script.md
```

### フェーズ3: 動画結合（手動配置後）
```bash
# すでに outputs/scenes/ に scene_01.mp4, scene_02.mp4 ... がある前提
python main.py "テーマ" --compose-only
```
- ffmpegにより動画が結合され、 outputs/final/final.mp4 が生成されます。
- ffmpeg未インストールの場合は導入手順の案内が表示されます。

## ログ表記
- 🎬 処理開始 / 結合開始
- ✅ 成功
- ❌ エラー
- 📝 情報
- 🚀 並列実行開始

## 制限事項（フェーズ1時点）
- Sora APIは未公開のため、実際の動画生成は手動対応（Soraモックで案内表示）。
- 生成スクリプトの品質はプロンプトやテーマ依存です。必要に応じて修正してください。

## 次のフェーズ予定
- フェーズ2: Sora APIモック → 実API公開後に切り替え（リトライ/エラーハンドリング強化）
- フェーズ3: 合成機能の拡張（BGMやテキスト挿入の自動化など）
- フェーズ4: 完全自動化（Sora/代替API）

## 参考
- OpenAI API: https://platform.openai.com/docs
- Sora: https://openai.com/sora
- ffmpeg: https://ffmpeg.org/documentation.html
