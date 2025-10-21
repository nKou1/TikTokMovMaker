from __future__ import annotations

import os
import shutil
import subprocess
from typing import List


class VideoComposerAgent:
    """Compose multiple scene videos into one final video using ffmpeg.

    This uses ffmpeg concat demuxer with a temporary file list and copies streams.
    """

    def compose_video(self, scene_videos: List[str], output_path: str) -> str:
        """Concatenate provided videos into a single output file.

        - Filters out None and non-existent paths
        - Creates a temporary concat list file in the same directory as output
        - Runs ffmpeg: ffmpeg -f concat -safe 0 -i concat_list.txt -c copy output.mp4
        - Returns the output path on success
        """
        valid_videos = [p for p in scene_videos if p and os.path.exists(p)]
        if not valid_videos:
            raise ValueError("結合対象の動画が見つかりません。outputs/scenes に動画を配置してください。")

        out_dir = os.path.dirname(output_path) or "."
        os.makedirs(out_dir, exist_ok=True)
        list_path = os.path.join(out_dir, "concat_list.txt")

        # Write list file
        with open(list_path, "w", encoding="utf-8") as f:
            for p in valid_videos:
                # Use escaped absolute path to avoid path issues
                abs_p = os.path.abspath(p)
                f.write(f"file '{abs_p}'\n")

        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            list_path,
            "-c",
            "copy",
            output_path,
        ]

        try:
            print("🎬 ffmpegで動画を結合中...", flush=True)
            subprocess.run(cmd, check=True)
        except FileNotFoundError:
            raise RuntimeError(
                "ffmpegが見つかりません。以下を参考にインストールしてください:\n"
                "- Mac: brew install ffmpeg\n"
                "- Linux: sudo apt install ffmpeg\n"
                "- Windows: https://ffmpeg.org/download.html\n"
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"ffmpegの実行に失敗しました: {e}")
        finally:
            try:
                os.remove(list_path)
            except Exception:
                pass

        print(f"✅ 結合完了: {output_path}")
        return output_path
