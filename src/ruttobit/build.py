"""Montaggio di un video a partire da video.yaml: animazioni, voce, presentatore, layout."""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from . import brand, cuts as cutlib, media, timeline
from .project import Segment, VideoConfig
from .render import render_scene
from .transcribe import transcribe

BG = "0x" + brand.BG[1:]   # come lo sfondo delle scene: nessun bordo visibile attorno alle animazioni
PIP = 0.15           # riquadro del viso: 15% della larghezza, nell'angolo in basso a destra
W, H = 1920, 1080


@dataclass
class Placed:
    """Animazione con clip risolta e istante di inizio sulla timeline."""
    clip: Path
    start: float
    dur: float
    pause: bool = False   # la voce si ferma per tutta la durata della clip

    @property
    def end(self) -> float:
        return self.start + self.dur


def default_segments(total: float, has_presenter: bool) -> list[Segment]:
    return [Segment(0, total, "presenter_pip" if has_presenter else "animation_only")]


def build_filtergraph(*, total: float, segments: list[Segment],
                      placed: list[Placed], presenter: bool) -> tuple[str, list[tuple[str, Path | None]]]:
    """Costruisce il filtergraph ffmpeg.

    Restituisce (filter_complex, ingressi): ingressi è l'elenco, nell'ordine degli `-i`
    successivi all'audio, di ("presenter", None) oppure ("anim", clip). Ogni uso di una
    sorgente in un segmento riceve un proprio ingresso, così non si riusa mai un'etichetta.
    """
    inputs: list[tuple[str, Path | None]] = []
    parts = [f"color=c={BG}:s={W}x{H}:d={total:.3f}:r=30,format=yuv420p[b0]"]
    cur = "b0"
    n = 0

    def add(kind: str, clip: Path | None) -> int:
        inputs.append((kind, clip))
        return len(inputs)  # indice -i (0 è l'audio)

    def overlay(label: str, x: str, y: str, enable: str) -> None:
        nonlocal cur, n
        n += 1
        out = f"b{n}"
        parts.append(f"[{cur}][{label}]overlay=x={x}:y={y}:enable='{enable}':eof_action=pass[{out}]")
        cur = out

    def interval(seg: Segment, a: Placed) -> tuple[float, float] | None:
        s, e = max(seg.start, a.start), min(seg.end, a.end)
        return (s, e) if e > s else None

    def anim_box(seg: Segment, a: Placed, bx: int, by: int, bw: int, bh: int) -> None:
        iv = interval(seg, a)
        if iv is None:
            return
        i = add("anim", a.clip)
        lab = f"a{i}"
        parts.append(f"[{i}:v]setpts=PTS-STARTPTS+{a.start:.3f}/TB,"
                     f"scale={bw}:{bh}:force_original_aspect_ratio=decrease[{lab}]")
        overlay(lab, f"{bx}+({bw}-w)/2", f"{by}+({bh}-h)/2", f"between(t,{iv[0]:.3f},{iv[1]:.3f})")

    def pres_fill(enable: str, bx: int, by: int, bw: int, bh: int) -> None:
        i = add("presenter", None)
        lab = f"p{i}"
        parts.append(f"[{i}:v]scale={bw}:{bh}:force_original_aspect_ratio=increase,"
                     f"crop={bw}:{bh}[{lab}]")
        overlay(lab, str(bx), str(by), enable)

    def pres_pip(enable: str) -> None:
        pw = W - int(W * (1 - PIP))
        i = add("presenter", None)
        lab = f"p{i}"
        parts.append(f"[{i}:v]scale={pw}:-2[{lab}]")
        overlay(lab, "W-w", "H-h", enable)

    def bg_fill(enable: str) -> None:
        nonlocal n
        n += 1
        parts.append(f"color=c={BG}:s={W}x{H}:d={total:.3f}:r=30,format=yuv420p[g{n}]")
        overlay(f"g{n}", "0", "0", enable)

    for seg in segments:
        layout = seg.layout
        if not presenter and layout in ("presenter_full", "presenter_pip", "split"):
            layout = "animation_only"   # senza presentatore resta solo l'animazione
        span = f"between(t,{seg.start:.3f},{seg.end:.3f})"
        if layout == "presenter_full":
            pres_fill(span, 0, 0, W, H)
        elif layout == "animation_only":
            for a in placed:
                anim_box(seg, a, 0, 0, W, H)
        elif layout == "presenter_pip":
            # tu a schermo intero; mentre c'è un'animazione: animazione con te in un riquadro
            pres_fill(span, 0, 0, W, H)
            ivs = [iv for iv in (interval(seg, a) for a in placed) if iv]
            if ivs:
                active = "+".join(f"between(t,{s_:.3f},{e_:.3f})" for s_, e_ in ivs)
                # animazione ridotta in alto a sinistra: l'angolo in basso a destra resta libero
                # per il riquadro del viso, che quindi non copre nulla; sotto, lo sfondo del tema
                bg_fill(active)
                for a in placed:
                    anim_box(seg, a, 0, 0, int(W * (1 - PIP)), int(H * (1 - PIP)))
                pres_pip(active)
        elif layout == "split":
            pres_fill(span, 0, 0, W // 2, H)
            for a in placed:
                anim_box(seg, a, W // 2, 0, W // 2, H)
    parts.append(f"[{cur}]null[v]")
    return ";".join(parts), inputs


def audio_mix(sounds: list[Placed], first: int) -> str:
    """Filtro che mescola alla voce (ingresso 0) l'audio delle animazioni che ne hanno uno
    (per ora la sigla), ognuna al suo istante. `first` è l'indice -i della prima di `sounds`."""
    if not sounds:
        return ""
    parts, labels = [], ["[0:a]"]
    for k, a in enumerate(sounds):
        ms = int(round(a.start * 1000))
        parts.append(f"[{first + k}:a]aresample=48000,adelay={ms}:all=1[s{k}]")
        labels.append(f"[s{k}]")
    # normalize=0: la voce resta al suo volume; duration=first: finisce con la voce
    parts.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0[aout]")
    return ";".join(parts)


def encode(*, audio: Path, presenter_file: Path | None, total: float,
           segments: list[Segment], placed: list[Placed], out: Path) -> None:
    fg, inputs = build_filtergraph(total=total, segments=segments, placed=placed,
                                   presenter=presenter_file is not None)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio)]
    for kind, clip in inputs:
        src = presenter_file if kind == "presenter" else clip
        cmd += ["-i", str(src)]
    sounds = [a for a in placed if media.has_audio(a.clip)]
    mix = audio_mix(sounds, len(inputs) + 1)
    for a in sounds:
        cmd += ["-i", str(a.clip)]
    if mix:
        fg += ";" + mix
    cmd += ["-filter_complex", fg, "-map", "[v]", "-map", "[aout]" if mix else "0:a"]
    cmd += ["-t", f"{total:.3f}"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)]
    subprocess.run(cmd, check=True)


def resolve_animations(cfg: VideoConfig, folder: Path, words: list[dict], build_dir: Path,
                       quality: str = "h", render: bool = True) -> list[Placed]:
    placed: list[Placed] = []
    for a in cfg.animations:
        base = a.at if a.at is not None else timeline.find_trigger(words, a.trigger, a.occurrence)  # type: ignore[arg-type]
        start = base + a.offset
        if a.clip:
            clip = folder / a.clip
        elif render:
            clip = render_scene(folder / "scenes.py", a.scene, build_dir / "media", quality)  # type: ignore[arg-type]
        else:
            continue
        placed.append(Placed(clip=clip, start=max(0.0, start), dur=media.duration(clip), pause=a.pause))
    return placed


def pauses(placed: list[Placed]) -> list[tuple[float, float]]:
    """(istante sul parlato, durata) di ogni pausa della voce, in ordine."""
    return sorted((a.start, a.dur) for a in placed if a.pause)


def shift(t: float, holds: list[tuple[float, float]]) -> float:
    """Istante `t` del parlato sulla timeline finale: dopo ogni pausa iniziata prima, + la sua durata."""
    return t + sum(d for h, d in holds if h < t)


def apply_pauses(src: Path, dest: Path, holds: list[tuple[float, float]], video: bool) -> Path:
    """Scrive in `dest` la registrazione con un silenzio (e, se c'è il video, il fotogramma fermo)
    lungo `d` all'istante `h` di ogni pausa."""
    cuts = [h for h, _ in holds]
    edges = [0.0, *cuts, None]
    parts, n = [], len(edges) - 1
    for i in range(n):
        a, b = edges[i], edges[i + 1]
        rng = f"start={a:.3f}" + (f":end={b:.3f}" if b is not None else "")
        pad = holds[i][1] if i < len(holds) else 0.0
        parts.append(f"[0:a]atrim={rng},asetpts=PTS-STARTPTS" + (f",apad=pad_dur={pad:.3f}" if pad else "") + f"[a{i}]")
        if video:
            parts.append(f"[0:v]trim={rng},setpts=PTS-STARTPTS"
                         + (f",tpad=stop_mode=clone:stop_duration={pad:.3f}" if pad else "") + f"[v{i}]")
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


def prepare_video(folder: Path, force: bool = False) -> tuple[Path, Path]:
    """Trascrive il parlato (se serve) in videos/<slug>/words.json, trova i tagli «stop, taglia»
    (cuts.yaml) e scrive transcript.txt sulla timeline finale, già senza i tagli.

    Senza `force` una trascrizione e un cuts.yaml esistenti si conservano (anche se corretti a mano).
    """
    cfg = VideoConfig.load(folder)
    words_file, transcript = folder / "words.json", folder / "transcript.txt"
    if force or not words_file.exists():
        transcribe(folder / cfg.source, words_file)
    words = timeline.load_words(words_file)
    if force or not (folder / cutlib.CUTS_FILE).exists():
        total = media.duration(folder / cfg.source) if (folder / cfg.source).exists() else \
            (words[-1]["end"] if words else 0.0)
        cutlib.save_cuts(folder, cutlib.find_cuts(words, total))
    transcript.write_text(cutlib.transcript(words, cutlib.load_cuts(folder)), encoding="utf-8")
    return words_file, transcript


def final_words(folder: Path, words_file: Path) -> tuple[list[dict], list[cutlib.Cut]]:
    """Parole sulla timeline finale (senza i tagli) e tagli: i trigger si cercano qui."""
    cuts = cutlib.load_cuts(folder)
    return cutlib.map_words(timeline.load_words(words_file), cuts), cuts


def plan_warnings(cfg: VideoConfig, total: float) -> list[str]:
    """Controlli di coerenza su segments e animazioni (non richiedono render)."""
    warns: list[str] = []
    segs = sorted(cfg.segments, key=lambda s: s.start)
    for a, b in zip(segs, segs[1:]):
        if b.start < a.end:
            warns.append(f"segmenti sovrapposti: {a.start}-{a.end} e {b.start}-{b.end}")
        elif b.start > a.end:
            warns.append(f"buco tra i segmenti: {a.end}-{b.start} (resta lo sfondo)")
    if segs and segs[0].start > 0:
        warns.append(f"nessun segmento da 0 a {segs[0].start}")
    if segs and segs[-1].end < total - 0.5:
        warns.append(f"nessun segmento da {segs[-1].end} alla fine ({total:.1f} s)")
    if segs and segs[-1].end > total + 0.5:
        warns.append(f"ultimo segmento oltre la fine del video ({total:.1f} s)")
    return warns


def plan_video(folder: Path) -> list[str]:
    """Riepilogo leggibile: tagli, istante di ogni animazione, segmenti, avvisi. Non renderizza."""
    cfg = VideoConfig.load(folder)
    words_file = folder / "words.json"
    if not words_file.exists():
        raise SystemExit(f"manca {words_file}: lancia prima 'ruttobit prepare {folder}'")
    words, cuts = final_words(folder, words_file)
    total = media.duration(folder / cfg.source) - sum(c.dur for c in cuts)
    lines = [f"Durata: {total:.1f} s" + (f" (tolti {sum(c.dur for c in cuts):.1f} s in {len(cuts)} tagli)" if cuts else "")]
    for c in cuts:
        lines.append(f"  taglio {c.start:7.1f}-{c.end:.1f} s dell'originale: {c.text}")
        if c.note:
            lines.append(f"ATTENZIONE: taglio a {c.start:.1f} s: {c.note}")
    starts = [max(0.0, (a.at if a.at is not None else
                        timeline.find_trigger(words, a.trigger, a.occurrence)) + a.offset)  # type: ignore[arg-type]
              for a in cfg.animations]
    # la durata delle pause è nota solo dopo il render: il riepilogo le indica senza spostare i tempi
    for a, st in zip(cfg.animations, starts):
        how = f"at={a.at}" if a.at is not None else f"trigger={a.trigger!r}"
        lines.append(f"  {st:7.1f} s  {a.scene or a.clip}  ({how})" + ("  [voce in pausa]" if a.pause else ""))
    for s in cfg.segments:
        lines.append(f"  {s.start:7.1f}-{s.end:.1f} s  {s.layout}")
    lines += [f"ATTENZIONE: {w}" for w in plan_warnings(cfg, total)]
    return lines


def build_video(folder: Path, build_root: Path, quality: str = "h", render: bool = True) -> list[Path]:
    cfg = VideoConfig.load(folder)
    build_dir = build_root / cfg.slug
    build_dir.mkdir(parents=True, exist_ok=True)

    video = folder / cfg.source          # la sua traccia audio è la voce
    if cfg.presenter and not media.has_video(video):
        raise SystemExit(f"{cfg.source} non ha una traccia video: imposta 'presenter: false' in video.yaml")
    words_file = folder / "words.json"
    if not words_file.exists():
        transcribe(video, words_file)
    words, cuts = final_words(folder, words_file)
    if cuts:   # prima si tolgono le frasi di servizio, poi si calcolano i tempi delle animazioni
        video = cutlib.apply_cuts(video, build_dir / "source-tagliato.mkv", cuts, media.duration(video),
                                  media.has_video(video))

    placed = resolve_animations(cfg, folder, words, build_dir, quality, render)
    holds = pauses(placed)
    if holds:   # la voce si ferma durante le animazioni con `pause` (es. la sigla)
        video = apply_pauses(video, build_dir / "source-con-pause.mkv", holds, media.has_video(video))
        for a in placed:
            a.start = shift(a.start, holds)
    total = media.duration(video)

    pfile = video if cfg.presenter else None
    segs = cfg.segments or default_segments(total, pfile is not None)
    out = build_dir / f"{cfg.slug}.mp4"
    encode(audio=video, presenter_file=pfile, total=total, segments=segs, placed=placed, out=out)
    return [out]
