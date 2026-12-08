"""Ricava i cambi capitolo dagli stessi file che la pipeline concatena."""

import json
import re
from pathlib import Path
import sys

import yaml

from ruttobit import cuts, media, timeline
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


def locate(words, phrases, lower, upper, fallback):
    """Primo richiamo utile nella trascrizione, con un limite per ogni quadro."""
    candidates = [word for word in words if lower <= word["start"] <= upper]
    tokens = [re.sub(r"[^a-zàèéìòù]", "", word["word"].lower()) for word in candidates]
    for phrase in phrases:
        target = phrase.split()
        for index in range(len(tokens) - len(target) + 1):
            if tokens[index:index + len(target)] == target:
                return candidates[index]["start"]
    return fallback


def storyboard(folder: Path, boundaries: list[float]) -> dict:
    words = cuts.map_words(timeline.load_words(folder / "words.json"), cuts.load_cuts(folder))
    start, end = boundaries[18:20]
    length = end - start
    frames = [
        ("TrovaCentro", 0.06, 0.25, ("puntatore lento", "puntatore veloce", "punto medio")),
        ("FondiListe", 0.30, 0.52, ("dummy", "fusione", "fondiamo", "fondi")),
        ("merge_diagram", 0.57, 0.69, ("confronto", "confrontiamo", "esempio")),
        ("CodaMerge", 0.74, 0.92, ("rimanenti", "rimasti", "rimane", "avanza")),
    ]
    if length <= 15:
        return {}
    cues = []
    for key, lower, upper, phrases in frames:
        low_time, high_time = start + length * lower, start + length * upper
        cues.append([locate(words, phrases, low_time, high_time, (low_time + high_time) / 2), key])
    return {"19": cues}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    boundaries = chapter_boundaries(folder)
    if boundaries[1] < 0.1:
        raise ValueError("L'apertura risulta interamente tagliata.")
    schedule = folder / "chapter_boundaries.json"
    schedule.write_text(json.dumps(boundaries), encoding="utf-8")
    cues = storyboard(folder, boundaries)
    folder.joinpath("cues.json").write_text(json.dumps(cues), encoding="utf-8")
    print(f"{len(boundaries) - 1} registrazioni, {boundaries[-1]:.2f} s dopo i tagli")
    print(f"Tempi per gli estratti sul merge sort: {cues.get('19', [])}")
    intro_end = round(boundaries[1], 3)
    path = folder / "video.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["animations"] = [
        {"scene": "Apertura", "at": 0.0},
        {"scene": "Sigla", "at": intro_end, "pause": True},
        {"scene": "ProgettoMSF", "at": intro_end + 0.001},
    ]
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
