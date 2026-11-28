"""Trascrizione con timestamp per parola (faster-whisper, extra opzionale)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def decode_audio(path: Path):
    """Audio mono a 16 kHz come array float32, decodificato con ffmpeg (evita PyAV di faster-whisper)."""
    import numpy as np

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def transcribe(audio: Path, out: Path, language: str = "it", model: str = "small") -> None:
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:  # pragma: no cover
        raise SystemExit("Installa l'extra: pip install -e '.[transcribe]'") from e

    segments, _ = WhisperModel(model).transcribe(decode_audio(audio), language=language, word_timestamps=True)
    words = [
        {"word": w.word.strip(), "start": w.start, "end": w.end}
        for s in segments
        for w in (s.words or [])
    ]
    out.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")


def format_transcript(words: list[dict], gap: float = 0.7, max_words: int = 14) -> str:
    """Testo leggibile con timestamp: una riga per frase (pausa > `gap` s o `max_words` parole)."""
    lines: list[list[dict]] = []
    for w in words:
        if lines and w["start"] - lines[-1][-1]["end"] <= gap and len(lines[-1]) < max_words:
            lines[-1].append(w)
        else:
            lines.append([w])
    out = []
    for ln in lines:
        t = ln[0]["start"]
        out.append(f"[{int(t // 60):02d}:{t % 60:04.1f}] {' '.join(w['word'] for w in ln)}")
    return "\n".join(out) + "\n"
