"""Synthesize the 8 narrated voiceover clips via macOS `say` + `afconvert` and update video/manifest.json."""

from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.build_explainer_video import SCENES


def synthesize_narration() -> None:
    root = Path(__file__).resolve().parent.parent
    video_dir = root / "video"
    audio_dir = video_dir / "audio"
    slides_dir = video_dir / "slides"
    audio_dir.mkdir(parents=True, exist_ok=True)

    manifest_scenes = []
    total_sec = 0.0

    for idx, sc in enumerate(SCENES):
        sid = sc["id"]
        wav_path = audio_dir / f"{sid}.wav"
        m4a_path = audio_dir / f"{sid}.m4a"
        png_path = slides_dir / f"{sid}.png"

        subprocess.run(
            [
                "say",
                "-v",
                "Samantha",
                "-r",
                "168",
                "--file-format=WAVE",
                "--data-format=LEI16@44100",
                "-o",
                str(wav_path),
                sc["narration"],
            ],
            check=True,
        )
        with wave.open(str(wav_path), "r") as wf:
            audio_dur = wf.getnframes() / float(wf.getframerate())

        subprocess.run(
            ["afconvert", "-f", "m4af", "-d", "aac", "-b", "128000", str(wav_path), str(m4a_path)],
            check=True,
        )
        wav_path.unlink(missing_ok=True)

        pad = 1.65 if idx == len(SCENES) - 1 else 1.15
        scene_dur = round(audio_dur + pad, 2)
        total_sec += scene_dur
        manifest_scenes.append(
            {
                "id": sid,
                "image_path": str(png_path),
                "audio_path": str(m4a_path),
                "duration_sec": scene_dur,
            }
        )
        print(f"Synthesized {idx+1}/8: {sid} | audio={audio_dur:.2f}s | slide_dur={scene_dur:.2f}s")

    manifest = {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "crossfade_sec": 0.5,
        "output_path": str(video_dir / "BC_First_Nations_AI_Commons_Explainer.mp4"),
        "scenes": manifest_scenes,
    }
    manifest_path = video_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Total narrated video duration: {total_sec:.1f}s ({total_sec/60.0:.2f} min)")


if __name__ == "__main__":
    synthesize_narration()
