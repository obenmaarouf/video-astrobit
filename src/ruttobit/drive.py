"""Download da Google Drive di file condivisi con "chiunque abbia il link" (nessuna chiave).

Usa gdown, che gestisce anche la conferma di Drive per i file grandi. I file devono essere condivisi
come "Chiunque abbia il link: Visualizzatore". Più file (uno per capitolo) si uniscono in ordine.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

_ID = re.compile(r"^[A-Za-z0-9_-]{10,}$")


def extract_file_id(link_or_id: str) -> str:
    """ID di un file o cartella da un link Drive (…/d/<id>/…, …/folders/<id>, …?id=<id>) o dall'ID stesso."""
    s = link_or_id.strip()
    for pat in (r"/d/([A-Za-z0-9_-]+)", r"/folders/([A-Za-z0-9_-]+)", r"[?&]id=([A-Za-z0-9_-]+)"):
        m = re.search(pat, s)
        if m:
            return m.group(1)
    if _ID.match(s):
        return s
    raise ValueError(f"non riesco a ricavare l'ID Drive da {link_or_id!r}")


def extract_file_ids(links: str) -> list[str]:
    """ID di uno o più link Drive separati da spazi, virgole, punti e virgola o a capo (in ordine)."""
    ids = [extract_file_id(p) for p in re.split(r"[\s,;]+", links.strip()) if p]
    if not ids:
        raise ValueError("nessun link Drive")
    return ids


def download(file_id: str, dest: Path) -> Path:
    try:
        import gdown
    except ImportError as e:  # pragma: no cover
        raise SystemExit("Installa gdown: pip install gdown") from e
    dest.parent.mkdir(parents=True, exist_ok=True)
    out = gdown.download(id=file_id, output=str(dest), quiet=False)
    if not out or not dest.exists() or dest.stat().st_size == 0:
        raise SystemExit(
            f"Download da Drive fallito per {file_id}. Controlla che il file sia condiviso come "
            "'Chiunque abbia il link: Visualizzatore' e che non sia stato superato il limite di download di Drive."
        )
    return dest


def fetch(file_ids: list[str], dest: Path,
          download: Callable[[str, Path], Path] = download) -> Path:
    """Scarica i file in `dest`; se sono più d'uno (un capitolo ciascuno) li unisce in ordine."""
    if len(file_ids) == 1:
        return download(file_ids[0], dest)
    from .media import concat
    parts_dir = dest.parent / "parts"
    parts = [download(fid, parts_dir / f"{i:02d}") for i, fid in enumerate(file_ids, 1)]
    return concat(parts, dest)
