"""Ingest di un video caricato su Drive: download (uno o più file), trascrizione, cartella del video."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

from . import drive, media
from .build import prepare_video
from .project import VideoConfig

NEW_YAML = """title: {slug}
source: raw/source       # file scaricato da Drive (video o audio), non versionato
{drive_line}
presenter: {presenter}   # true = compari tu (file con video); false = solo animazioni. Rilevato dal file, modificabile

# Da compilare dopo la trascrizione (transcript.txt).
animations: []
segments: []
"""

NEW_SCENES = '''"""Scene Manim del video; si compongono con i blocchi di ruttobit.kit."""
from ruttobit.kit.schedule import SchedulePlayer  # noqa: F401
'''

_DRIVE_LINE = re.compile(r"^drive_video:.*$", re.MULTILINE)


def drive_line(file_ids: list[str]) -> str:
    if len(file_ids) == 1:
        return f"drive_video: {file_ids[0]}   # ID del file su Google Drive"
    return f"drive_video: [{', '.join(f'"{i}"' for i in file_ids)}]   # ID dei file su Google Drive, uniti in quest'ordine"


def ingest(slug: str, links: str, root: Path,
           download: Callable[[str, Path], Path] = drive.download,
           prepare: Callable[..., tuple[Path, Path]] = prepare_video,
           detect_video: Callable[[Path], bool] = media.has_video,
           fetch: Callable[..., Path] = drive.fetch) -> Path:
    """Prepara videos/<corso>/<video>/ (`slug` = "corso/video") dai file su Drive. Restituisce la cartella.

    `links`: uno o più link (o ID) separati da spazi o virgole, uno per capitolo, in ordine.
    """
    parts = slug.split("/")
    if len(parts) != 2 or not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", p) for p in parts):
        raise ValueError(f"il nome deve essere 'corso/video' (lettere, cifre, - _ .), non {slug!r}")
    file_ids = drive.extract_file_ids(links)
    folder = root / "videos" / slug
    folder.mkdir(parents=True, exist_ok=True)
    yaml_file = folder / "video.yaml"
    source = VideoConfig.load(folder).source if yaml_file.exists() else "raw/source"
    src = folder / source
    fetch(file_ids, src, download=download)
    if not yaml_file.exists():
        yaml_file.write_text(
            NEW_YAML.format(slug=parts[1], drive_line=drive_line(file_ids),
                            presenter=str(detect_video(src)).lower()),
            encoding="utf-8")
    else:
        # nuova registrazione per un video esistente: aggiorna i file Drive, il resto non si tocca
        text = yaml_file.read_text(encoding="utf-8")
        line = drive_line(file_ids)
        text = _DRIVE_LINE.sub(lambda _: line, text, count=1) if _DRIVE_LINE.search(text) else text + line + "\n"
        yaml_file.write_text(text, encoding="utf-8")
    if not (folder / "scenes.py").exists():
        (folder / "scenes.py").write_text(NEW_SCENES, encoding="utf-8")
    prepare(folder, force=True)
    return folder
