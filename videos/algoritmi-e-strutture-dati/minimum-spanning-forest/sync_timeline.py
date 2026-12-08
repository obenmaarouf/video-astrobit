"""Ricava i cambi capitolo dagli stessi file che la pipeline concatena."""

import json
from pathlib import Path
import sys

import yaml

from ruttobit import cuts, media
from ruttobit.project import VideoConfig


def chapter_boundaries(folder: Path) -> list[float]:
    config = VideoConfig.load(folder)
    source = folder / config.source
    parts = source.parent / "parts"
    edits = cuts.load_cuts(folder)
    starts = [0.0]
    elapsed = 0.0
    for index in range(1, len(config.drive_ids) + 1):
        elapsed += media.duration(parts / f"{index:02d}")
        starts.append(elapsed)
    starts[-1] = media.duration(source)
    return [max(0.0, cuts.map_time(time, edits)) for time in starts]


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    boundaries = chapter_boundaries(folder)
    if boundaries[1] < 0.1:
        raise ValueError("L'apertura risulta interamente tagliata.")
    schedule = folder / "chapter_boundaries.json"
    schedule.write_text(json.dumps(boundaries), encoding="utf-8")
    intro_end = round(boundaries[1], 3)
    path = folder / "video.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["animations"] = [
        {"scene": "Apertura", "at": 0.0},
        {"scene": "Sigla", "at": intro_end, "pause": True},
        {"scene": "ProgettoMSF", "at": intro_end + 0.001},
    ]
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
