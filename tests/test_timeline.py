import pytest

from ruttobit.timeline import find_trigger

WORDS = [
    {"word": "Se", "start": 0.0, "end": 0.2},
    {"word": "due", "start": 0.2, "end": 0.5},
    {"word": "transazioni", "start": 0.5, "end": 1.2},
    {"word": "leggono,", "start": 1.2, "end": 1.6},
    {"word": "Due", "start": 2.0, "end": 2.2},
    {"word": "transazioni", "start": 2.2, "end": 2.9},
]


def test_prima_occorrenza_ignora_maiuscole_e_punteggiatura():
    assert find_trigger(WORDS, "LEGGONO") == 1.2


def test_frase_e_occorrenza():
    assert find_trigger(WORDS, "due transazioni") == 0.2
    assert find_trigger(WORDS, "due transazioni", occurrence=2) == 2.0


def test_non_trovato():
    with pytest.raises(LookupError):
        find_trigger(WORDS, "checkpoint")


def test_trascrizione_leggibile():
    from ruttobit.transcribe import format_transcript

    out = format_transcript(WORDS, gap=0.3)
    assert out.splitlines()[0].startswith("[00:00.0] Se due transazioni leggono,")
    assert out.splitlines()[1].startswith("[00:02.0] Due transazioni")


def test_decode_audio_con_ffmpeg(tmp_path):
    import shutil
    import subprocess

    np = pytest.importorskip("numpy")
    if shutil.which("ffmpeg") is None:
        pytest.skip("serve ffmpeg")
    f = tmp_path / "a.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=red:s=64x64:d=2:r=5",
                    "-f", "lavfi", "-i", "sine=d=2", "-shortest", "-f", "mp4", str(f)], check=True)
    from ruttobit.transcribe import decode_audio

    a = decode_audio(f)
    assert a.dtype == np.float32 and abs(len(a) - 2 * 16000) < 1600
