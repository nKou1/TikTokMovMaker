from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List


@dataclass
class Scene:
    """Represents a single scene parsed from the Markdown script."""

    scene_number: int
    title: str
    time_range: str
    visual: str
    text: str = ""
    bgm: str = ""

    @property
    def duration(self) -> int:
        """Calculate duration in seconds from the time_range like '0-5秒' or '0-5'."""
        m = re.search(r"(\d+)\s*[-〜~]\s*(\d+)", self.time_range)
        if not m:
            return 0
        start, end = int(m.group(1)), int(m.group(2))
        d = max(0, end - start)
        # clamp to a reasonable bound
        return d


class MDParserAgent:
    """Parses a Markdown TikTok script into a list of Scene objects."""

    SCENE_BLOCK_RE = re.compile(
        r"###\s*シーン(\d+):\s*(.+?)\n((?:- \*\*.+?\*\*:.+?\n?)+)",
        re.MULTILINE,
    )

    def parse_script(self, md_content: str) -> List[Scene]:
        """Parse the Markdown content and return a list of scenes.

        Uses regex to extract scene blocks and fields: 時間, ビジュアル, テキスト, BGM/効果音.
        """
        scenes: List[Scene] = []
        for m in self.SCENE_BLOCK_RE.finditer(md_content):
            number = int(m.group(1))
            title = m.group(2).strip()
            block = m.group(3)

            time_range = self._extract_field(block, "時間") or ""
            visual = self._extract_field(block, "ビジュアル") or ""
            text = self._extract_field(block, "テキスト") or ""
            bgm = self._extract_field(block, "BGM/効果音") or self._extract_field(block, "BGM") or ""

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
        return sorted(scenes, key=lambda s: s.scene_number)

    def _extract_field(self, content: str, field_name: str) -> str:
        """Extract a value for a specific field in the scene block.

        Example of matched line:
        - **時間**: 0-5秒
        """
        # Allow variations like '- **時間**: 0-5秒' possibly with spaces
        pattern = rf"- \*\*{re.escape(field_name)}\*\*:\s*(.+)"
        m = re.search(pattern, content)
        return m.group(1).strip() if m else ""

    def load_and_parse(self, filepath: str) -> List[Scene]:
        """Read a file and parse scenes from it."""
        with open(filepath, "r", encoding="utf-8") as f:
            return self.parse_script(f.read())
