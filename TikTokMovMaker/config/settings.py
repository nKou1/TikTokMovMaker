from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Optional

from dotenv import load_dotenv


@dataclass
class AppConfig:
    """Application configuration for TikTokMovMaker.

    - Loads environment variables
    - Ensures output directories exist on initialization
    - Provides TikTok-specific defaults (vertical 9:16, max 60s)
    """

    # OpenAI
    openai_api_key: Optional[str] = field(default=None)

    # TikTok video settings
    aspect_ratio: str = field(default="9:16")
    max_duration_sec: int = field(default=60)

    # Paths
    project_root: str = field(default_factory=lambda: os.path.abspath("TikTokMovMaker"))
    outputs_dir: str = field(init=False)
    scripts_dir: str = field(init=False)
    scenes_dir: str = field(init=False)
    final_dir: str = field(init=False)

    # Concurrency
    max_parallel: int = field(default=3)

    def __post_init__(self) -> None:
        # Load .env first time only
        load_dotenv(override=False)

        # Pull API key from env if not provided
        if not self.openai_api_key:
            self.openai_api_key = os.getenv("OPENAI_API_KEY")

        # Build output paths
        self.outputs_dir = os.path.join(self.project_root, "outputs")
        self.scripts_dir = os.path.join(self.outputs_dir, "scripts")
        self.scenes_dir = os.path.join(self.outputs_dir, "scenes")
        self.final_dir = os.path.join(self.outputs_dir, "final")

        # Ensure directories exist
        for p in (self.outputs_dir, self.scripts_dir, self.scenes_dir, self.final_dir):
            os.makedirs(p, exist_ok=True)

        # Guardrails
        if self.max_parallel < 1:
            self.max_parallel = 1

    def info(self) -> str:
        """Human-friendly summary for logging."""
        return (
            f"📝 設定 読み込み完了\n"
            f"- アスペクト比: {self.aspect_ratio}\n"
            f"- 最大尺: {self.max_duration_sec}s\n"
            f"- 出力: {self.outputs_dir}\n"
            f"- 並列数: {self.max_parallel}\n"
        )
