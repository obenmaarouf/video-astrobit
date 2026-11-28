"""Utilità ffprobe/ffmpeg."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout
    return float(out.strip())


def has_video(path: Path) -> bool:
    """True se il file ha una vera traccia video (le copertine incorporate negli mp3 non contano)."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
         "stream=codec_name:stream_disposition=attached_pic", "-of", "json", str(path)],
        check=True, capture_output=True, text=True).stdout
    streams = json.loads(out).get("streams", [])
    return any(not st.get("disposition", {}).get("attached_pic") for st in streams)


def has_audio(path: Path) -> bool:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
         "-of", "csv=p=0", str(path)], check=True, capture_output=True, text=True).stdout
    return bool(out.strip())


def video_size(path: Path) -> tuple[int, int]:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
         "-of", "json", str(path)], check=True, capture_output=True, text=True).stdout
    for st in json.loads(out).get("streams", []):
        if st.get("width") and st.get("height"):
            return int(st["width"]), int(st["height"])
    raise ValueError(f"{path} non ha una traccia video")


# Formato intermedio comune: Matroska con audio FLAC (senza perdite, nessun ritardo di codifica,
# così i tempi della trascrizione restano esatti) e, se c'è, video H.264 a 30 fps.
_AUDIO = ["-c:a", "flac", "-ar", "48000", "-ac", "2"]
_VIDEO = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]


def concat(parts: list[Path], dest: Path) -> Path:
    """Unisce in ordine più registrazioni (tutte audio o tutte video) in un unico file `dest`.

    I file possono avere formati diversi: si ricodificano in un formato comune. I video si
    scalano alla risoluzione del primo, con bande dello sfondo se il rapporto d'aspetto cambia.
    """
    if not parts:
        raise ValueError("nessun file da unire")
    kinds = [has_video(p) for p in parts]
    if any(kinds) and not all(kinds):
        solo = ", ".join(p.name for p, k in zip(parts, kinds) if not k)
        raise SystemExit(f"registrazioni miste: {solo} senza video, le altre con video. Servono tutte uguali")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in parts:
        cmd += ["-i", str(p)]
    n = len(parts)
    if all(kinds):
        w, h = video_size(parts[0])
        fg = "".join(
            f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
            f"setsar=1,fps=30,format=yuv420p[v{i}];[{i}:a]aresample=48000,"
            f"aformat=channel_layouts=stereo[a{i}];" for i in range(n))
        fg += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        cmd += ["-filter_complex", fg, "-map", "[v]", "-map", "[a]", *_VIDEO, *_AUDIO]
    else:
        fg = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))
        fg += "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]"
        cmd += ["-filter_complex", fg, "-map", "[a]", *_AUDIO]
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([*cmd, "-f", "matroska", str(dest)], check=True)
    return dest
