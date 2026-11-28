"""Ancoraggio delle animazioni alle parole del parlato (trascrizione con timestamp)."""
from __future__ import annotations

import json
import re
from pathlib import Path

_PUNCT = re.compile(r"[^\w']+", re.UNICODE)


def _norm(text: str) -> str:
    return _PUNCT.sub("", text.lower())


def load_words(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def find_trigger(words: list[dict], trigger: str, occurrence: int = 1) -> float:
    """Istante (s) in cui inizia la `occurrence`-esima ricorrenza di `trigger`.

    `trigger` può essere una frase di più parole. Il confronto ignora maiuscole e punteggiatura.
    """
    target = [_norm(t) for t in trigger.split() if _norm(t)]
    if not target:
        raise ValueError("trigger vuoto")
    norm = [_norm(w["word"]) for w in words]
    seen = 0
    for i in range(len(norm) - len(target) + 1):
        if norm[i:i + len(target)] == target:
            seen += 1
            if seen == occurrence:
                return float(words[i]["start"])
    raise LookupError(f"trigger {trigger!r} (occorrenza {occurrence}) non trovato nella trascrizione")
