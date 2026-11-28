import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from ruttobit import brand
from ruttobit.build import build_video, plan_video, plan_warnings, prepare_video
from ruttobit.media import duration, has_video
from ruttobit.project import Animation, Segment, VideoConfig

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="serve ffmpeg")


def _ff(*args: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def _size(p: Path) -> str:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", str(p)],
                         check=True, capture_output=True, text=True).stdout
    return out.strip()


@pytest.fixture
def video(tmp_path: Path) -> Path:
    f = tmp_path / "videos" / "prova"
    (f / "raw").mkdir(parents=True)
    # video con voce (sinusoide) e immagine rossa
    _ff("-f", "lavfi", "-i", "color=c=red:s=1280x720:d=6:r=25", "-f", "lavfi", "-i", "sine=d=6",
        "-shortest", "-f", "mp4", str(f / "raw/source"))
    _ff("-f", "lavfi", "-i", "color=c=blue:s=1920x1080:d=2:r=25", str(f / "anim.mp4"))
    words = [{"word": "ciao", "start": 0.0, "end": 0.5}, {"word": "scatta", "start": 2.0, "end": 2.5}]
    (f / "words.json").write_text(json.dumps(words))
    (f / "video.yaml").write_text(yaml.safe_dump({
        "title": "Prova",
        "animations": [{"clip": "anim.mp4", "trigger": "scatta"}],
        "segments": [{"start": 0, "end": 2, "layout": "presenter_full"},
                     {"start": 2, "end": 4, "layout": "presenter_pip"},
                     {"start": 4, "end": 6, "layout": "split"}],
    }))
    return f


def test_validazioni():
    with pytest.raises(ValueError):
        Animation(trigger="x")                        # né scene né clip
    with pytest.raises(ValueError):
        Animation(clip="x.mp4")                       # né trigger né at
    with pytest.raises(ValueError):
        Animation(clip="x.mp4", trigger="a", at=1.0)  # entrambi
    with pytest.raises(ValueError):
        Segment(0, 5, layout="boh")
    with pytest.raises(ValueError):
        Segment(5, 5)


def test_build_con_presentatore(video: Path, tmp_path: Path):
    outs = build_video(video, tmp_path / "build", render=False)
    names = {o.name: o for o in outs}
    assert set(names) == {"prova.mp4"}
    assert _size(names["prova.mp4"]) == "1920,1080"
    assert abs(duration(names["prova.mp4"]) - 6) < 0.3


def test_solo_audio_senza_presentatore(video: Path, tmp_path: Path):
    _ff("-f", "lavfi", "-i", "sine=d=6", "-f", "mp3", str(video / "raw/source"))
    assert not has_video(video / "raw/source")
    with pytest.raises(SystemExit):                       # presenter true ma niente video
        build_video(video, tmp_path / "build", render=False)
    cfg = yaml.safe_load((video / "video.yaml").read_text())
    cfg.update({"presenter": False})
    (video / "video.yaml").write_text(yaml.safe_dump(cfg))
    outs = build_video(video, tmp_path / "build", render=False)
    assert [o.name for o in outs] == ["prova.mp4"]


def test_copertina_incorporata_non_conta_come_video(tmp_path: Path):
    _ff("-f", "lavfi", "-i", "sine=d=1", "-f", "lavfi", "-i", "color=c=red:s=64x64:d=1:r=1",
        "-map", "0", "-map", "1", "-c:v", "mjpeg", "-frames:v", "1",
        "-disposition:v", "attached_pic", str(tmp_path / "c.mp3"))
    assert not has_video(tmp_path / "c.mp3")


def test_prepare_riusa_trascrizione_salvo_force(video: Path, monkeypatch):
    import ruttobit.build as b

    chiamate = []
    monkeypatch.setattr(b, "transcribe", lambda src, out: (chiamate.append(src),
                        out.write_text(json.dumps([{"word": "nuova", "start": 0, "end": 1}]))))
    words, transcript = prepare_video(video)
    assert chiamate == [] and "scatta" in transcript.read_text()      # riusata
    prepare_video(video, force=True)
    assert len(chiamate) == 1 and "nuova" in transcript.read_text()  # rifatta


def test_plan(video: Path):
    lines = plan_video(video)
    assert any("2.0 s" in l and "anim.mp4" in l for l in lines)
    assert not any(l.startswith("ATTENZIONE") for l in lines)


def test_avvisi_segmenti():
    cfg = VideoConfig(slug="a", title="t", segments=[Segment(1, 4), Segment(3, 5), Segment(7, 9)])
    w = plan_warnings(cfg, 10)
    assert any("sovrapposti" in x for x in w)
    assert any("buco" in x for x in w)
    assert any("da 0 a 1" in x for x in w)
    assert any("alla fine" in x for x in w)


def _pixel(video: Path, t: float, x: int, y: int) -> tuple:
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1",
                          "-vf", f"format=rgb24,crop=1:1:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    return tuple(out)


def _vicino(a: tuple, b: tuple, tol: int = 12) -> bool:
    return all(abs(i - j) <= tol for i, j in zip(a, b))


def test_pip_mostra_solo_te_senza_animazione(tmp_path: Path):
    """presenter_pip: tu a tutto schermo; durante l'animazione animazione + te nel riquadro."""
    from ruttobit.build import Placed, encode

    _ff("-f", "lavfi", "-i", "color=c=red:s=1280x720:d=6:r=25", "-f", "lavfi", "-i", "sine=d=6",
        "-shortest", "-f", "mp4", str(tmp_path / "cam.mp4"))
    _ff("-f", "lavfi", "-i", "color=c=blue:s=1920x1080:d=2:r=25", str(tmp_path / "an.mp4"))
    segs = [Segment(0, 6, "presenter_pip")]
    placed = [Placed(tmp_path / "an.mp4", 2.0, 2.0)]
    rosso, blu = (255, 0, 0), (0, 0, 255)

    encode(audio=tmp_path / "cam.mp4", presenter_file=tmp_path / "cam.mp4", total=6,
           segments=segs, placed=placed, out=tmp_path / "h.mp4")
    assert _vicino(_pixel(tmp_path / "h.mp4", 1, 960, 540), rosso)      # prima: solo tu
    assert _vicino(_pixel(tmp_path / "h.mp4", 3, 600, 400), blu)        # durante: animazione
    assert _vicino(_pixel(tmp_path / "h.mp4", 3, 1800, 1000), rosso)    # e tu nel riquadro in basso a destra
    assert _vicino(_pixel(tmp_path / "h.mp4", 3, 1600, 900), blu)       # che non copre l'animazione
    sfondo = tuple(int(brand.BG[i:i + 2], 16) for i in (1, 3, 5))
    assert _vicino(_pixel(tmp_path / "h.mp4", 3, 1800, 500), sfondo)    # fascia libera a destra, sfondo del tema
    assert _vicino(_pixel(tmp_path / "h.mp4", 5, 960, 540), rosso)      # dopo: solo tu



def test_concat_audio_in_ordine(tmp_path: Path):
    from ruttobit.media import concat
    a, b = tmp_path / "01", tmp_path / "02"
    _ff("-f", "lavfi", "-i", "sine=f=440:d=2", "-f", "mp3", str(a))
    _ff("-f", "lavfi", "-i", "sine=f=880:d=3:sample_rate=22050", "-ac", "1", "-f", "wav", str(b))
    out = concat([a, b], tmp_path / "source")
    assert not has_video(out) and abs(duration(out) - 5) < 0.15


def test_concat_video_risoluzioni_diverse(tmp_path: Path):
    from ruttobit.media import concat, video_size
    a, b = tmp_path / "01", tmp_path / "02"
    _ff("-f", "lavfi", "-i", "color=c=red:s=1280x720:d=2:r=25", "-f", "lavfi", "-i", "sine=d=2",
        "-shortest", "-f", "mp4", str(a))
    _ff("-f", "lavfi", "-i", "color=c=blue:s=720x1280:d=1:r=30", "-f", "lavfi", "-i", "sine=d=1",
        "-shortest", "-f", "mp4", str(b))
    out = concat([a, b], tmp_path / "source")
    assert video_size(out) == (1280, 720) and abs(duration(out) - 3) < 0.15


def test_concat_misto_rifiutato(tmp_path: Path):
    from ruttobit.media import concat
    a, b = tmp_path / "01", tmp_path / "02"
    _ff("-f", "lavfi", "-i", "color=c=red:s=320x240:d=1", "-f", "lavfi", "-i", "sine=d=1",
        "-shortest", "-f", "mp4", str(a))
    _ff("-f", "lavfi", "-i", "sine=d=1", "-f", "mp3", str(b))
    with pytest.raises(SystemExit):
        concat([a, b], tmp_path / "source")


def test_build_con_tagli(video: Path, tmp_path: Path):
    # la frase da 0,5 a 1,5 s si taglia: il trigger "scatta" (2,0 s) passa a 1,0 s e il video dura 5 s
    (video / "cuts.yaml").write_text("- {start: 0.5, end: 1.5, text: adesso animazione stop taglia}\n")
    assert any("1.0 s  anim.mp4" in r for r in plan_video(video))
    outs = build_video(video, tmp_path / "build", render=False)
    assert abs(duration(outs[0]) - 5) < 0.3


def _volume(p: Path, start: float, dur: float) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(start), "-t", str(dur), "-i", str(p),
                          "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(err.split("mean_volume:")[1].split("dB")[0])


def test_audio_delle_animazioni_mescolato_alla_voce(tmp_path: Path):
    """Una clip con audio (come la sigla) si sente al suo istante, sopra la voce."""
    f = tmp_path / "videos" / "suono"
    (f / "raw").mkdir(parents=True)
    _ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "6", "-f", "matroska",
        str(f / "raw/source"))                                       # voce: silenzio
    _ff("-f", "lavfi", "-i", "color=c=blue:s=1920x1080:d=1.5:r=25",
        "-f", "lavfi", "-i", "sine=f=1000:d=1.5:r=48000", "-shortest", str(f / "sigla.mp4"))
    (f / "words.json").write_text(json.dumps([{"word": "ciao", "start": 0.0, "end": 0.5}]))
    (f / "video.yaml").write_text(yaml.safe_dump({
        "title": "Suono", "presenter": False, "animations": [{"clip": "sigla.mp4", "at": 3.0}]}))
    out = build_video(f, tmp_path / "build", render=False)[0]
    assert abs(duration(out) - 6) < 0.2
    assert _volume(out, 0.5, 2.0) < -60          # prima della clip: solo la voce (silenzio)
    assert _volume(out, 3.3, 1.0) > -30          # durante la clip: il suo tono


def test_pausa_della_voce_durante_la_sigla(tmp_path: Path):
    """Con `pause` la voce si ferma per tutta la clip e le animazioni dopo si spostano con lei."""
    f = tmp_path / "videos" / "pausa"
    (f / "raw").mkdir(parents=True)
    _ff("-f", "lavfi", "-i", "sine=f=440:d=6:r=48000", "-f", "matroska", str(f / "raw/source"))  # voce: tono
    _ff("-f", "lavfi", "-i", "color=c=blue:s=1920x1080:d=2:r=25",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "2", str(f / "sigla.mp4"))  # sigla muta
    _ff("-f", "lavfi", "-i", "color=c=green:s=1920x1080:d=1:r=25", str(f / "dopo.mp4"))
    (f / "words.json").write_text(json.dumps([{"word": "ciao", "start": 0.0, "end": 0.5},
                                              {"word": "dopo", "start": 4.0, "end": 4.5}]))
    (f / "video.yaml").write_text(yaml.safe_dump({
        "title": "Pausa", "presenter": False,
        "animations": [{"clip": "sigla.mp4", "at": 2.0, "pause": True},
                       {"clip": "dopo.mp4", "trigger": "dopo"}]}))
    assert any("[voce in pausa]" in r for r in plan_video(f))
    out = build_video(f, tmp_path / "build", render=False)[0]
    assert abs(duration(out) - 8) < 0.2          # 6 s di voce + 2 s di sigla
    assert _volume(out, 0.5, 1.0) > -30          # prima: la voce
    assert _volume(out, 2.3, 1.4) < -60          # durante la sigla la voce tace
    assert _volume(out, 4.3, 1.0) > -30          # poi riprende da dove si era fermata
    # "dopo" (4,0 s sul parlato) parte a 6,0 s: a 6,5 s lo schermo è verde
    _ff("-ss", "6.5", "-i", str(out), "-frames:v", "1", "-vf", "scale=1:1", "-f", "rawvideo",
        "-pix_fmt", "rgb24", str(tmp_path / "px.rgb"))
    r, g, b = (tmp_path / "px.rgb").read_bytes()[:3]
    assert g > 100 and r < 80 and b < 80
