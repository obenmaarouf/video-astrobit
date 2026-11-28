"""Configurazione di un video (videos/<slug>/video.yaml)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

LAYOUTS = ("animation_only", "presenter_full", "presenter_pip", "split")


@dataclass
class Segment:
    start: float          # secondi sulla timeline finale
    end: float
    layout: str = "animation_only"

    def __post_init__(self) -> None:
        if self.layout not in LAYOUTS:
            raise ValueError(f"layout sconosciuto: {self.layout!r} (ammessi: {LAYOUTS})")
        if self.end <= self.start:
            raise ValueError("end deve essere maggiore di start")


@dataclass
class Animation:
    """Un'animazione sovrapposta al video: una scena Manim di scenes.py (`scene`) o un mp4 (`clip`).

    L'inizio è dato da `trigger` (parola o frase del parlato, cercata in words.json) oppure da
    `at` (secondi). `occurrence` sceglie la ripetizione del trigger, `offset` sposta l'inizio.
    Con `pause` la voce si ferma per tutta l'animazione (es. la sigla dopo il saluto) e riprende
    alla sua fine: `at` e `trigger` restano sui tempi del parlato, il resto si sposta da solo.
    """
    scene: str | None = None
    clip: str | None = None
    trigger: str | None = None
    at: float | None = None
    occurrence: int = 1
    offset: float = 0.0
    pause: bool = False

    def __post_init__(self) -> None:
        if (self.scene is None) == (self.clip is None):
            raise ValueError("indica esattamente uno tra 'scene' e 'clip'")
        if (self.trigger is None) == (self.at is None):
            raise ValueError("indica esattamente uno tra 'trigger' e 'at'")
        if self.occurrence < 1:
            raise ValueError("occurrence deve essere >= 1")


@dataclass
class VideoConfig:
    slug: str
    title: str
    source: str = "raw/source"          # file scaricato da Drive (video o solo audio); la voce si estrae da qui
    drive_video: str | list[str] | None = None   # ID Drive del file (o lista, un capitolo ciascuno): la CI lo scarica in `source`
    presenter: bool = True              # true = compari tu (serve un file con video); false = solo animazioni
    animations: list[Animation] = field(default_factory=list)
    segments: list[Segment] = field(default_factory=list)

    @property
    def drive_ids(self) -> list[str]:
        """ID Drive in ordine (vuota se il file non viene da Drive)."""
        if self.drive_video is None:
            return []
        return [self.drive_video] if isinstance(self.drive_video, str) else [str(i) for i in self.drive_video]

    @classmethod
    def load(cls, folder: Path) -> "VideoConfig":
        data = yaml.safe_load((folder / "video.yaml").read_text(encoding="utf-8")) or {}
        anims = [Animation(**a) for a in data.pop("animations", None) or []]
        segs = [Segment(**s) for s in data.pop("segments", None) or []]
        return cls(slug=folder.name, animations=anims, segments=segs, **data)
