"""Tagli vocali: le frasi di servizio chiuse da «stop, taglia» si tolgono prima del montaggio.

Regola: «stop, taglia» cancella sé stesso e tutto ciò che è stato detto dall'ultima pausa
(almeno `PAUSE` = 3 secondi di silenzio tra due parole), tornando indietro al massimo `MAX_BACK`
secondi. I tagli sono intervalli sulla registrazione originale e si salvano in `cuts.yaml`
(modificabile a mano). Prima di cercare i trigger delle animazioni le parole tagliate si
eliminano e le altre si spostano sulla timeline finale, così le animazioni restano allineate.
"""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import yaml

from .timeline import _norm
from .transcribe import format_transcript

PAUSE = 3.0      # s di silenzio che separano la frase da tagliare da quella prima
MAX_BACK = 20.0  # s massimi di parlato tagliati da un solo marcatore
MARGIN = 0.25    # s di silenzio lasciati attorno a ogni taglio (al più metà della pausa)
CUTS_FILE = "cuts.yaml"

_STOP = re.compile(r"^stop+(?:pa)?$")
_TAGLIA = re.compile(r"^tagli\w*$")          # taglia, taglio, tagliare, tagliamo…
_FUSED = re.compile(r"^stop+(?:pa)?tagli\w*$")   # «stop-taglia» trascritto come una parola


@dataclass
class Cut:
    start: float              # secondi sulla registrazione originale
    end: float
    text: str = ""            # parlato eliminato, per controllo
    note: str = ""            # avviso (es. nessuna pausa trovata)

    @property
    def dur(self) -> float:
        return self.end - self.start


def find_markers(words: list[dict]) -> list[tuple[int, int]]:
    """Indici (primo, ultimo) di ogni «stop, taglia» nella trascrizione."""
    norm = [_norm(w["word"]) for w in words]
    out, i = [], 0
    while i < len(norm):
        if _FUSED.match(norm[i]):
            out.append((i, i)); i += 1
        elif _STOP.match(norm[i]) and i + 1 < len(norm) and _TAGLIA.match(norm[i + 1]):
            out.append((i, i + 1)); i += 2
        else:
            i += 1
    return out


def find_cuts(words: list[dict], total: float, pause: float = PAUSE, max_back: float = MAX_BACK,
              margin: float = MARGIN) -> list[Cut]:
    """Tagli per ogni «stop, taglia»: dall'ultima pausa prima del marcatore alla parola dopo."""
    cuts: list[Cut] = []
    floor = 0                                   # non si risale oltre il marcatore precedente
    for first, last in find_markers(words):
        b, note = first, ""
        while True:
            if b == floor:
                break
            if words[b]["start"] - words[b - 1]["end"] >= pause:
                break                           # trovata la pausa prima della frase
            if words[first]["start"] - words[b - 1]["start"] > max_back:
                b, note = first, f"nessuna pausa di {pause:g} s entro {max_back:g} s: tolto solo il marcatore"
                break
            b -= 1
        if b > 0:
            prev_end = words[b - 1]["end"]
            start = prev_end + min(margin, (words[b]["start"] - prev_end) / 2)
        else:
            start = max(0.0, words[0]["start"] - margin)
        if last + 1 < len(words):
            nxt = words[last + 1]["start"]
            end = nxt - min(margin, (nxt - words[last]["end"]) / 2)
        else:
            end = total
        text = " ".join(w["word"] for w in words[b:last + 1])
        cuts.append(Cut(round(start, 3), round(max(end, start), 3), text, note))
        floor = last + 1
    return merge(cuts)


def merge(cuts: list[Cut]) -> list[Cut]:
    out: list[Cut] = []
    for c in sorted(cuts, key=lambda c: c.start):
        if out and c.start <= out[-1].end:
            p = out[-1]
            out[-1] = Cut(p.start, max(p.end, c.end), f"{p.text} {c.text}".strip(),
                          "; ".join(n for n in (p.note, c.note) if n))
        else:
            out.append(c)
    return out


def keeps(cuts: list[Cut], total: float) -> list[tuple[float, float]]:
    """Intervalli della registrazione originale che restano nel video."""
    out, t = [], 0.0
    for c in merge(cuts):
        if c.start > t:
            out.append((t, min(c.start, total)))
        t = max(t, c.end)
    if t < total:
        out.append((t, total))
    return [(a, b) for a, b in out if b - a > 1e-3]


def map_time(t: float, cuts: list[Cut]) -> float:
    """Istante originale `t` sulla timeline finale (dentro un taglio: inizio del taglio)."""
    shift = 0.0
    for c in merge(cuts):
        if t >= c.end:
            shift += c.dur
        elif t > c.start:
            return c.start - shift
    return t - shift


def map_words(words: list[dict], cuts: list[Cut]) -> list[dict]:
    """Parole sulla timeline finale; quelle con il centro dentro un taglio si eliminano."""
    out = []
    for w in words:
        mid = (w["start"] + w["end"]) / 2
        if any(c.start <= mid < c.end for c in cuts):
            continue
        out.append({**w, "start": round(map_time(w["start"], cuts), 3),
                    "end": round(map_time(w["end"], cuts), 3)})
    return out


def load_cuts(folder: Path) -> list[Cut]:
    f = folder / CUTS_FILE
    if not f.exists():
        return []
    data = yaml.safe_load(f.read_text(encoding="utf-8")) or []
    return merge([Cut(**c) for c in data])


def save_cuts(folder: Path, cuts: list[Cut]) -> Path:
    f = folder / CUTS_FILE
    head = ("# Tagli vocali (secondi sulla registrazione originale), trovati da «stop, taglia».\n"
            "# Si possono correggere a mano: 'ruttobit prepare' senza --force li conserva.\n")
    rows = [{k: v for k, v in (("start", c.start), ("end", c.end), ("text", c.text), ("note", c.note)) if v != ""}
            for c in cuts]
    body = yaml.safe_dump(rows, allow_unicode=True, sort_keys=False, width=200) if rows else "[]\n"
    f.write_text(head + body, encoding="utf-8")
    return f


def transcript(words: list[dict], cuts: list[Cut]) -> str:
    """transcript.txt sulla timeline finale, con una riga ✂ dove c'era ogni taglio.

    Ogni taglio chiude la riga in corso, così la riga ✂ cade proprio nel punto della giuntura.
    """
    out: list[str] = []
    rest = words
    for c in cuts:
        before = [w for w in rest if (w["start"] + w["end"]) / 2 < c.start]
        rest = [w for w in rest if (w["start"] + w["end"]) / 2 >= c.end]
        if before:
            out += format_transcript(map_words(before, cuts)).splitlines()
        t = map_time(c.start, cuts)
        note = f" ({c.note})" if c.note else ""
        out.append(f"[{_mmss(t)}] ✂ tagliati {c.dur:.1f} s ({_mmss(c.start)}–{_mmss(c.end)} "
                   f"sull'originale): {c.text}{note}")
    if rest:
        out += format_transcript(map_words(rest, cuts)).splitlines()
    return "\n".join(out) + "\n"


def _mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def apply_cuts(src: Path, dest: Path, cuts: list[Cut], total: float, video: bool) -> Path:
    """Scrive in `dest` la registrazione senza i tagli (Matroska, audio FLAC: tempi esatti).

    Ogni pezzo ha 10 ms di dissolvenza audio ai bordi, per non sentire clic sulle giunture.
    Con il video i tagli cadono al fotogramma più vicino (scarto massimo di un fotogramma).
    """
    ks = keeps(cuts, total)
    if not ks:
        raise SystemExit("i tagli coprono tutta la registrazione: controlla cuts.yaml")
    fade = 0.01
    parts = []
    for i, (a, b) in enumerate(ks):
        af = f"atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={fade},afade=t=out:st={max(0.0, b - a - fade):.3f}:d={fade}"
        parts.append(f"[0:a]{af}[a{i}]")
        if video:
            parts.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}]")
    n = len(ks)
    if video:
        fg = ";".join(parts) + ";" + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        maps = ["-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p"]
    else:
        fg = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]"
        maps = ["-map", "[a]"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-filter_complex", fg, *maps,
                    "-c:a", "flac", "-f", "matroska", str(dest)], check=True)
    return dest
