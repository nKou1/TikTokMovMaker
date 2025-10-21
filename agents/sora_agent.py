from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional

from agents.md_parser import Scene


class SoraAgent:
    """Mock-ready Sora agent.

    Currently operates in mock_mode: prints prompts and guides manual placement.
    """

    def __init__(self, api_key: Optional[str] = None, max_parallel: int = 3, mock_mode: bool = True) -> None:
        self.api_key = api_key
        self.max_parallel = max(1, max_parallel)
        self.mock_mode = mock_mode

    def generate_scene_video(self, scene: Scene, output_dir: str) -> Optional[str]:
        """Generate a video for a scene.

        Mock mode: prints the prompt and returns None.
        Future: call OpenAI Sora API, download the video, and return the file path.
        """
        prompt = self._create_sora_prompt(scene)
        if self.mock_mode:
            print("📝 モックモード: 以下のプロンプトをSoraに入力してください:\n")
            print(prompt)
            print("\n👉 生成した動画を次の場所に保存してください:")
            print(f"   {output_dir}\\scene_{scene.scene_number:02d}.mp4\n")
            return None
        else:
            # Placeholder for future real API call
            # url = self._call_sora_api(prompt)
            # path = os.path.join(output_dir, f"scene_{scene.scene_number:02d}.mp4")
            # self._download_video(url, path)
            # return path
            raise NotImplementedError("Sora API はまだ実装されていません。")

    def generate_scenes_parallel(self, scenes: List[Scene], output_dir: str) -> List[Optional[str]]:
        """Generate videos for multiple scenes in parallel using ThreadPoolExecutor."""
        print("🚀 並列実行開始: シーン動画の生成")
        results: List[Optional[str]] = [None] * len(scenes)
        with ThreadPoolExecutor(max_workers=self.max_parallel) as ex:
            future_to_idx = {
                ex.submit(self.generate_scene_video, scene, output_dir): i
                for i, scene in enumerate(scenes)
            }
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    results[idx] = future.result()
                except Exception as e:
                    print(f"❌ シーン{scenes[idx].scene_number} の生成でエラー: {e}")
                    results[idx] = None
        return results

    def _create_sora_prompt(self, scene: Scene) -> str:
        """Create an optimized Sora prompt for the scene."""
        lines = [
            f"【Soraプロンプト】",
            scene.visual.strip(),
            "",
            "【設定】",
            "- アスペクト比: 9:16 (縦型)",
            "- スタイル: high energy, visually engaging",
        ]
        dur = scene.duration or 5
        lines.append(f"- 時間: {dur}秒")
        return "\n".join(lines)

    # def _download_video(self, url: str, output_path: str) -> None:
    #     """Download the video via HTTP (placeholder for future real API)."""
    #     import requests
    #     r = requests.get(url, stream=True, timeout=60)
    #     r.raise_for_status()
    #     with open(output_path, "wb") as f:
    #         for chunk in r.iter_content(chunk_size=8192):
    #             if chunk:
    #                 f.write(chunk)