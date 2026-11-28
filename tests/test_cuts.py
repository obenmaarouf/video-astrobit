import shutil
import subprocess
from pathlib import Path

import pytest

from ruttobit.cuts import (Cut, apply_cuts, find_cuts, find_markers, keeps, load_cuts, map_time, map_words,
                           save_cuts, transcript)
from ruttobit.timeline import find_trigger


def W(*items):
    """Parole da (testo, inizio, fine)."""
    return [{"word": t, "start": s, "end": e} for t, s, e in items]


# «Il log registra tutto. [pausa] Adesso parte l'animazione, stop, taglia. [pausa] Il checkpoint…»
FRASI = W(("Il", 0.0, 0.2), ("log", 0.2, 0.5), ("registra", 0.5, 1.0), ("tutto.", 1.0, 1.4),
          ("Adesso", 4.5, 4.8), ("parte", 4.8, 5.1), ("l'animazione,", 5.1, 5.8), ("stop,", 5.9, 6.2),
          ("taglia.", 6.2, 6.6),
          ("Il", 8.0, 8.1), ("checkpoint", 8.1, 8.7), ("salva.", 8.7, 9.1))


def test_marcatore_varianti():
    assert find_markers(W(("Stop.", 0, 1), ("Taglio!", 1, 2))) == [(0, 1)]
    assert find_markers(W(("stop-taglia", 0, 1))) == [(0, 0)]
    assert find_markers(W(("la", 0, 1), ("taglia", 1, 2), ("dell'input", 2, 3))) == []   # "taglia" da solo no
    assert find_markers(W(("stop", 0, 1), ("qui", 1, 2))) == []


def test_taglio_dall_ultima_pausa():
    [c] = find_cuts(FRASI, total=10.0)
    assert c.text == "Adesso parte l'animazione, stop, taglia."
    assert c.start == pytest.approx(1.65) and c.end == pytest.approx(7.75)   # 0,25 s di margine per lato
    assert c.note == ""


def test_animazioni_allineate_dopo_il_taglio():
    cuts = find_cuts(FRASI, total=10.0)
    parole = map_words(FRASI, cuts)
    assert [w["word"] for w in parole] == ["Il", "log", "registra", "tutto.", "Il", "checkpoint", "salva."]
    # "checkpoint" era a 8,1 s; ora è a 8,1 - 6,1 = 2,0 s, e il trigger lo trova lì
    assert find_trigger(parole, "checkpoint") == pytest.approx(2.0)
    with pytest.raises(LookupError):
        find_trigger(parole, "animazione")          # le parole tagliate non fanno da trigger


def test_pausa_breve_non_basta():
    # 1,6 s di silenzio non bastano (servono 3 s): si risale fino all'inizio, entro i 20 s
    parole = W(("prima", 0.0, 0.5), ("frase", 2.1, 2.5), ("stop", 2.6, 2.9), ("taglia", 2.9, 3.2), ("dopo", 6.5, 7.0))
    [c] = find_cuts(parole, total=7.5)
    assert c.text == "prima frase stop taglia"


def test_ripresa_dopo_errore_senza_pausa_lunga():
    # pause brevi (0,3 s) per più di 20 s: si toglie solo il marcatore, con un avviso
    parole = W(*[(f"p{i}", i * 1.0, i * 1.0 + 0.7) for i in range(30)], ("stop", 30.0, 30.3), ("taglia", 30.3, 30.7),
               ("riprendo", 32.0, 32.5))
    [c] = find_cuts(parole, total=33.0)
    assert c.text == "stop taglia" and "nessuna pausa" in c.note


def test_due_marcatori_di_fila_non_si_scavalcano():
    parole = W(("ok", 0, 0.5), ("errore", 4.0, 4.5), ("stop", 4.6, 4.9), ("taglia", 4.9, 5.2),
               ("ancora", 5.4, 5.8), ("stop", 5.9, 6.2), ("taglia", 6.2, 6.6), ("bene", 8.0, 8.4))
    cuts = find_cuts(parole, total=9.0)
    assert len(cuts) == 1   # i due tagli si toccano e si uniscono
    assert [w["word"] for w in map_words(parole, cuts)] == ["ok", "bene"]


def test_marcatore_in_fondo_taglia_fino_alla_fine():
    parole = W(("fine.", 0, 0.5), ("saluti", 4.0, 4.4), ("stop", 4.5, 4.8), ("taglia", 4.8, 5.1))
    [c] = find_cuts(parole, total=7.0)
    assert c.end == 7.0 and keeps([c], 7.0) == [(0.0, pytest.approx(0.75))]


def test_map_time_e_keeps():
    cuts = [Cut(2, 4), Cut(6, 7)]
    assert keeps(cuts, 10) == [(0.0, 2), (4, 6), (7, 10)]
    assert map_time(1, cuts) == 1 and map_time(5, cuts) == 3 and map_time(8, cuts) == 5
    assert map_time(3, cuts) == 2   # dentro un taglio: inizio del taglio


def test_cuts_yaml_e_transcript(tmp_path: Path):
    cuts = find_cuts(FRASI, total=10.0)
    save_cuts(tmp_path, cuts)
    assert load_cuts(tmp_path) == cuts
    save_cuts(tmp_path, [])
    assert load_cuts(tmp_path) == []
    testo = transcript(FRASI, cuts)
    righe = testo.splitlines()
    assert righe[0].startswith("[00:00.0] Il log registra tutto.")
    assert "✂ tagliati 6.1 s" in righe[1] and "Adesso parte" in righe[1]
    assert righe[2].startswith("[00:01.9] Il checkpoint")


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="serve ffmpeg")
@pytest.mark.parametrize("video", [False, True])
def test_apply_cuts_durata(tmp_path: Path, video: bool):
    from ruttobit.media import duration, has_video
    src = tmp_path / "source"
    args = (["-f", "lavfi", "-i", "color=c=red:s=320x240:d=8:r=30"] if video else []) + \
        ["-f", "lavfi", "-i", "sine=d=8", "-shortest", "-f", "mp4" if video else "mp3", str(src)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)
    out = apply_cuts(src, tmp_path / "cut.mkv", [Cut(1.65, 6.25)], duration(src), video)
    assert abs(duration(out) - 3.4) < 0.1 and has_video(out) == video
