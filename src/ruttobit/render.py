"""Render delle scene Manim."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

QUALITY = {"l": "-ql", "m": "-qm", "h": "-qh", "k": "-qk"}


def render_scene(scenes_file: Path, scene: str, media_dir: Path, quality: str = "h") -> Path:
    """Renderizza `scene` e restituisce il percorso dell'mp4 prodotto."""
    cmd = [sys.executable, "-m", "manim", QUALITY[quality], "--media_dir", str(media_dir),
           "--format", "mp4", "-o", scene, str(scenes_file), scene]
    subprocess.run(cmd, check=True)
    found = sorted(media_dir.glob(f"videos/{scenes_file.stem}/*/{scene}.mp4"),
                   key=lambda p: p.stat().st_mtime)
    if not found:
        raise FileNotFoundError(f"Manim non ha prodotto {scene}.mp4 in {media_dir}")
    return found[-1]
