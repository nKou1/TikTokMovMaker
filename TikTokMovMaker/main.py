from __future__ import annotations

import argparse
import glob
import os
import sys
from typing import List, Optional

from TikTokMovMaker.config.settings import AppConfig
from TikTokMovMaker.agents.content_generator import ContentGeneratorAgent
from TikTokMovMaker.agents.md_parser import MDParserAgent, Scene
from TikTokMovMaker.agents.video_composer import VideoComposerAgent


def print_separator(title: str) -> None:
    print("=" * 42)
    print(title)
    print("=" * 42)


def format_scene_output(scene: Scene, scenes_dir: str) -> str:
    path = os.path.join(scenes_dir, f"scene_{scene.scene_number:02d}.mp4")
    dur = scene.duration or 5
    lines = [
        "==========================================",
        f"シーン{scene.scene_number}: {scene.title}",
        "==========================================",
        "【Soraプロンプト】",
        scene.visual.strip(),
        "",
        "【設定】",
        f"- 時間: {dur}秒",
        "- アスペクト比: 9:16 (縦型)",
        "- スタイル: high energy, visually engaging",
        "",
        "👉 上記プロンプトをChatGPT Soraに入力してください",
        "👉 生成された動画を以下に保存:",
        f"   {path}",
        "==========================================",
    ]
    return "\n".join(lines)


def generate_or_load_script(theme: str, duration: int, script_path: Optional[str], cfg: AppConfig) -> str:
    if script_path:
        print("📝 既存スクリプトを読み込みます...")
        with open(script_path, "r", encoding="utf-8") as f:
            return f.read()
    print("🎬 GPT-4oでスクリプトを生成中...")
    agent = ContentGeneratorAgent(api_key=cfg.openai_api_key)
    md = agent.generate_tiktok_script(theme=theme, target_duration=duration)
    # Save with a safe filename
    safe_theme = "".join(ch for ch in theme if ch.isalnum() or ch in ("_", "-"))[:40]
    filename = f"{safe_theme or 'script'}_tiktok.md"
    saved = agent.save_script(md, filename)
    print(f"✅ スクリプトを保存しました: {saved}")
    return md


def handle_compose_only(cfg: AppConfig) -> int:
    print("🎬 動画結合を開始します（--compose-only）...")
    pattern = os.path.join(cfg.scenes_dir, "scene_*.mp4")
    files = sorted(glob.glob(pattern))
    if not files:
        print("❌ 結合対象の動画が見つかりません。outputs/scenes に scene_XX.mp4 を配置してください。")
        return 1
    output_path = os.path.join(cfg.final_dir, "final.mp4")
    try:
        VideoComposerAgent().compose_video(files, output_path)
        print(f"✅ 最終動画: {output_path}")
        return 0
    except Exception as e:
        print(f"❌ 結合エラー: {e}")
        return 2


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="TikTokMovMaker フェーズ1/3 ツール")
    parser.add_argument("theme", help="動画テーマ（例: 美味しいラーメンの作り方）")
    parser.add_argument("--duration", type=int, default=60, help="動画の長さ（秒）")
    parser.add_argument("--script", type=str, default=None, help="既存Markdownスクリプトのパス")
    parser.add_argument("--compose-only", action="store_true", help="シーン動画の結合のみ実行")
    args = parser.parse_args(argv)

    cfg = AppConfig()
    print(cfg.info())

    if args.compose_only:
        return handle_compose_only(cfg)

    try:
        md_content = generate_or_load_script(args.theme, args.duration, args.script, cfg)
    except Exception as e:
        print(f"❌ スクリプト生成エラー: {e}")
        return 2

    # Show script
    print_separator("生成されたスクリプト（抜粋）")
    print(md_content[:3000])  # avoid flooding console

    # Parse and show scenes/prompts
    parser_agent = MDParserAgent()
    scenes = parser_agent.parse_script(md_content)

    if not scenes:
        print("❌ シーンが解析できませんでした。スクリプトの形式をご確認ください。")
        return 3

    print(f"📝 シーン数: {len(scenes)}")

    for scene in scenes:
        print(format_scene_output(scene, cfg.scenes_dir))

    print("✅ フェーズ1 完了: プロンプトをSoraに入力し、動画を outputs/scenes/ に保存してください。")
    print("💡 動画を配置後、結合するには --compose-only を使います。例: python main.py \"テーマ\" --compose-only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
