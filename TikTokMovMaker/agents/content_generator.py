from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from openai import OpenAI


class ContentGeneratorAgent:
    """Generates TikTok video planning scripts in Markdown using OpenAI GPT-4o.

    Methods
    -------
    - generate_tiktok_script(theme: str, target_duration: int = 60) -> str
      Generate a Markdown script for a TikTok video.
    - save_script(script: str, filename: str) -> str
      Save the Markdown script under outputs/scripts and return the path.
    """

    def __init__(self, api_key: Optional[str] = None) -> None:
        """Initialize the OpenAI client.

        Parameters
        ----------
        api_key: Optional[str]
            OpenAI API key. If not provided, it will be read from the environment.
        """
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            raise ValueError("OPENAI_API_KEY is not set. Please set it in your environment or .env file.")
        self.client = OpenAI(api_key=key)

    def generate_tiktok_script(self, theme: str, target_duration: int = 60) -> str:
        """Generate a TikTok planning script in Markdown.

        The output follows the specified Markdown template and includes multiple scenes
        each 3–7 seconds long. The model used is GPT-4o with temperature 0.8.

        Parameters
        ----------
        theme: str
            Overall theme for the video.
        target_duration: int
            Target total duration in seconds (default 60).

        Returns
        -------
        str
            The generated Markdown script content.
        """
        system_prompt = (
            "あなたはTikTok動画の企画作成に特化したアシスタントです。"
            "以下のMarkdown形式に厳密に従い、日本語で短く明快に記述してください。"
            "各シーンは3-7秒程度、視覚描写はAIが理解しやすい具体的な指示で、"
            "縦型9:16前提で高エネルギーかつ視覚的に引き込む表現にしてください。\n\n"
            "# TikTok動画: [タイトル]\n\n"
            "## メタデータ\n"
            "- テーマ: [テーマ]\n"
            "- 総尺: [秒数]秒\n"
            "- ターゲット: [ターゲット層]\n"
            "- スタイル: [動画スタイル]\n\n"
            "## シーン構成\n\n"
            "### シーン1: [シーンタイトル]\n"
            "- **時間**: [開始秒]-[終了秒]秒\n"
            "- **ビジュアル**: [Sora2に指示する視覚的な描写]\n"
            "- **テキスト**: [画面に表示するテキスト]\n"
            "- **BGM/効果音**: [推奨音楽・効果音]\n"
        )
        user_prompt = (
            f"テーマ: {theme}\n"
            f"総尺目標: {target_duration}秒\n"
            "出力は上記テンプレートに従い、複数のシーン（少なくとも8〜12シーン相当）を含めてください。"
        )

        # Using the new responses API if available; falling back to chat.completions otherwise
        try:
            resp = self.client.chat.completions.create(
                model="gpt-4o",
                temperature=0.8,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = resp.choices[0].message.content if resp.choices else ""
        except Exception:
            # Fallback to responses API signature (newer SDK)
            resp = self.client.responses.create(
                model="gpt-4o",
                temperature=0.8,
                input=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = resp.output_text

        if not content:
            raise RuntimeError("生成に失敗しました。モデルからの出力が空です。")
        return content

    def save_script(self, script: str, filename: str) -> str:
        """Save the script into outputs/scripts and return the file path.

        Parameters
        ----------
        script: str
            Markdown content.
        filename: str
            File name (e.g., script.md). If it lacks extension, .md will be appended.
        """
        base = "TikTokMovMaker/outputs/scripts"
        os.makedirs(base, exist_ok=True)
        if not filename.lower().endswith(".md"):
            filename += ".md"
        path = os.path.join(base, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(script)
        return path
