import re
from dataclasses import dataclass
from typing import List


@dataclass
class Scene:
    """Represents a single scene in a TikTok video script."""
    scene_number: int
    title: str
    time_range: str
    visual: str
    text: str = ""
    bgm: str = ""

    @property
    def duration(self) -> int:
        """Calculate scene duration from time_range (e.g., '0-5秒')."""
        match = re.search(r'(\d+)-(\d+)', self.time_range)
        if match:
            start, end = int(match.group(1)), int(match.group(2))
            return end - start
        return 5  # Default 5 seconds


class MDParserAgent:
    """Parses a Markdown TikTok script into a list of Scene objects."""

    def parse_script(self, md_content: str) -> List[Scene]:
        """Parse the Markdown content and return a list of scenes.

        Uses regex to extract scene blocks and fields: 時間, ビジュアル, テキスト, BGM/効果音.
        """
        scenes: List[Scene] = []

        # より柔軟なパターン：シーンブロック全体を抽出
        scene_pattern = r'###\s*シーン(\d+):\s*(.+?)\n(.*?)(?=###\s*シーン\d+:|---|\Z)'
        matches = re.finditer(scene_pattern, md_content, re.DOTALL | re.MULTILINE)

        for match in matches:
            number = int(match.group(1))
            title = match.group(2).strip()
            block = match.group(3)

            # 各フィールドを抽出（複数行対応）
            time_range = self._extract_field_multiline(block, "時間")
            visual = self._extract_field_multiline(block, "ビジュアル")
            text = self._extract_field_multiline(block, "テキスト")
            bgm = self._extract_field_multiline(block, "BGM/効果音") or self._extract_field_multiline(block, "BGM")

            if time_range or visual:  # 少なくとも時間かビジュアルがあればシーンとして認識
                scenes.append(
                    Scene(
                        scene_number=number,
                        title=title,
                        time_range=time_range,
                        visual=visual,
                        text=text,
                        bgm=bgm,
                    )
                )

        print(f"✅ {len(scenes)}個のシーンを解析しました")
        return sorted(scenes, key=lambda s: s.scene_number)

    def _extract_field_multiline(self, content: str, field_name: str) -> str:
        """Extract a value for a specific field, supporting multiline content.

        Example of matched lines:
        - **時間**: 0-5秒
        - **ビジュアル**:
          フライパンにごま油を垂らし...
          カメラは上から俯瞰...
        """
        # フィールド名から次のフィールドまで、または次の---まで、または終端まで
        pattern = rf'- \*\*{re.escape(field_name)}\*\*:\s*(.*?)(?=\n- \*\*|\n---|\Z)'
        match = re.search(pattern, content, re.DOTALL)

        if match:
            value = match.group(1).strip()
            # &nbsp; や余分な空白を削除
            value = re.sub(r'&nbsp;', ' ', value)
            # 複数行を1行にまとめる（改行を空白に変換）
            value = re.sub(r'\s+', ' ', value)
            return value.strip()

        return ""

    def load_and_parse(self, filepath: str) -> List[Scene]:
        """Read a file and parse scenes from it."""
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return self.parse_script(content)