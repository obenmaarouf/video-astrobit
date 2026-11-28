"""Audio della sigla Astrobit, sintetizzato da zero (numpy + scipy, nessun campione esterno).

Segue i tempi della scena `Sigla`:
1. volo: rombo del razzo (rumore filtrato che pulsa appena) con sotto un piccolo carillon in
   La maggiore (arpeggi di La, Fa diesis minore e Mi, su un bordone basso);
2. uscita: il rombo cresce e uno swish sale di frequenza spostandosi a destra, dove il razzo
   esce dall'inquadratura;
3. silenzio mentre compare il marchio;
4. lampo della stella: un luccichio breve, rintocchi puri in salita sull'accordo di La, che
   risolve il carillon.

Funzione pura: `sintetizza()` restituisce il segnale stereo, `scrivi()` lo salva in WAV.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000

# carillon: tre arpeggi (Hz), uno per accordo, e il bordone corrispondente
ARPEGGI = [
    ([440.00, 554.37, 659.26, 880.00], 110.00),   # La
    ([369.99, 440.00, 554.37, 739.99], 92.50),    # Fa# minore
    ([329.63, 415.30, 493.88, 659.26], 82.41),    # Mi
]
PASSO = 0.22         # distanza tra le note dell'arpeggio
INIZIO = 0.25        # prima nota
PLIN = 1760.0        # La acuto: la tonica, dopo il Mi del terzo arpeggio (base del luccichio)


def _t(n: int) -> np.ndarray:
    return np.arange(n) / SR


def _filtro(x: np.ndarray, tipo: str, f, ordine: int = 2) -> np.ndarray:
    return sosfilt(butter(ordine, f, btype=tipo, fs=SR, output="sos"), x)


def _attacco(n: int, ms: float) -> np.ndarray:
    k = min(n, int(SR * ms / 1000))
    a = np.ones(n)
    a[:k] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
    return a


def _pan(x: np.ndarray, p) -> np.ndarray:
    """Panoramica a potenza costante: p = -1 sinistra, 0 centro, 1 destra (numero o array)."""
    ang = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)], axis=1)


def _metti(bus: np.ndarray, x: np.ndarray, t0: float) -> None:
    i = int(round(t0 * SR))
    if i >= len(bus):
        return
    x = x[: len(bus) - i]
    bus[i:i + len(x)] += x


def nota(f: float, durata: float = 1.2, tau: float = 0.45) -> np.ndarray:
    """Nota di carillon: parziali armoniche che si spengono, le acute prima."""
    t = _t(int(durata * SR))
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * k / tau)
            for k, a in ((1, 1.0), (2, 0.3), (3, 0.1), (4.2, 0.04)))
    return y * _attacco(len(t), 4)


def scintilla(f: float = PLIN, rng: np.random.Generator | None = None) -> np.ndarray:
    """Luccichio della stella, stereo e breve (circa 0,6 s): quattro rintocchi puri ravvicinati
    che salgono sull'accordo di La (La, Do#, Mi, La), con un soffio d'aria acutissimo all'attacco.
    Solo sinusoidi quasi pure e appena scordate tra sinistra e destra: brillante, non metallico
    (niente modulazione FM né parziali inarmoniche)."""
    rng = rng or np.random.default_rng(1)
    n = int(0.75 * SR)
    t = _t(n)
    y = np.zeros((n, 2))
    for k, (r, ritardo, amp, p) in enumerate(((1, 0.0, 1.0, -0.25), (1.26, 0.035, 0.7, 0.3),
                                              (1.5, 0.07, 0.55, -0.4), (2, 0.105, 0.45, 0.45))):
        tt = np.clip(t - ritardo, 0, None)
        inv = np.exp(-tt / (0.16 - 0.02 * k)) * _attacco(n, 1.5) * (t >= ritardo)
        for c, scord in ((0, 0.998), (1, 1.002)):          # coro: un filo diverso per orecchio
            fr = f * r * scord
            voce = np.sin(2 * np.pi * fr * tt) + 0.12 * np.sin(4 * np.pi * fr * tt) * np.exp(-tt / 0.05)
            y[:, c] += amp * voce * inv * (0.5 + 0.5 * (p if c else -p))
    aria = np.stack([_filtro(rng.standard_normal(n), "highpass", 7000, 4) for _ in range(2)], axis=1)
    y += 0.25 * aria * (np.exp(-t / 0.06) * _attacco(n, 3))[:, None]
    y *= np.interp(t, [0, 0.6, 0.75], [1, 1, 0])[:, None]
    return y


def _riverbero(x: np.ndarray, rng: np.random.Generator, coda: float = 1.1,
               tau: float = 0.32) -> np.ndarray:
    """Riverbero stereo: convoluzione con rumore che decade (diverso a sinistra e a destra)."""
    t = _t(int(coda * SR))
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t / tau)[:, None]
    ir[: int(0.012 * SR)] = 0                                   # predelay
    ir = np.stack([_filtro(ir[:, c], "lowpass", 5000) for c in range(2)], axis=1)
    ir /= np.sqrt((ir ** 2).sum(axis=0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], axis=1)


def sintetizza(durata: float, t_uscita: float, t_nome: float, t_lampo: float,
               seme: int = 7) -> np.ndarray:
    """Segnale stereo (n, 2) in [-1, 1] della durata data, sincronizzato con la sigla."""
    rng = np.random.default_rng(seme)
    n = int(round(durata * SR))
    t = _t(n)

    # 1. rombo del razzo: basso cupo (rumore marrone) e fiamma (banda media) che pulsa
    marrone = np.cumsum(rng.standard_normal(n))
    basso = _filtro(_filtro(marrone, "highpass", 25), "lowpass", 160, 4)
    basso /= np.abs(basso).max()
    fiamma = _filtro(rng.standard_normal(n), "bandpass", (350, 1400))
    tremolo = 1 + 0.35 * _filtro(rng.standard_normal(n), "lowpass", 9) / 0.05
    fiamma *= np.clip(tremolo, 0.3, 1.7) / np.abs(fiamma).max()
    spinta = np.interp(t, [0, 0.5, t_uscita, t_uscita + 0.55 * (t_nome - t_uscita), t_nome + 0.1],
                       [0, 1, 1, 1.8, 0])
    rombo = (0.3 * basso + 0.1 * fiamma) * spinta
    via = np.clip((t - t_uscita) / (t_nome - t_uscita), 0, 1) ** 2   # il razzo se ne va a destra
    bus = _pan(rombo, -0.15 + 0.95 * via)

    # 2. swish: rumore in bande strette, il centro sale da 300 a 7000 Hz con l'accelerazione
    bianco = rng.standard_normal(n)
    fc = 300 * (7000 / 300) ** via
    swish = np.zeros(n)
    for b in np.geomspace(250, 9000, 22):
        banda = _filtro(bianco, "bandpass", (b / 1.12, b * 1.12))
        swish += banda * np.exp(-0.5 * (np.log(b / fc) / 0.35) ** 2)
    forma = np.where(t < t_nome - 0.05, via ** 1.5,
                     np.exp(-np.clip(t - (t_nome - 0.05), 0, None) / 0.09))
    forma[t < t_uscita] = 0
    swish *= forma / (np.abs(swish * forma).max() + 1e-9)
    bus += _pan(0.9 * swish, 0.95 * via)

    # 3. carillon e bordone durante il volo
    musica = np.zeros((n, 2))
    for i, (note, radice) in enumerate(ARPEGGI):
        t0 = INIZIO + i * len(note) * PASSO
        for j, f in enumerate(note):
            _metti(musica, _pan(0.22 * nota(f), 0.3 * (-1) ** j), t0 + j * PASSO)
        fine = INIZIO + (i + 1) * len(note) * PASSO if i < len(ARPEGGI) - 1 else t_uscita + 0.25
        m = int((fine - t0 + 0.4) * SR)
        tt = _t(m)
        bordone = (np.sin(2 * np.pi * radice * tt) + 0.4 * np.sin(2 * np.pi * radice * 1.5 * tt))
        bordone *= np.interp(tt, [0, 0.15, fine - t0, fine - t0 + 0.4], [0, 1, 1, 0])
        _metti(musica, _pan(0.10 * bordone, 0), t0)

    # 4. luccichio sul lampo della stella, dopo il silenzio
    _metti(musica, 0.45 * scintilla(rng=rng), t_lampo)

    bus += musica + 0.28 * _riverbero(musica, rng)
    bus *= np.interp(t, [0, durata - 0.25, durata], [1, 1, 0])[:, None]
    return 0.55 * bus / np.abs(bus).max()     # circa -20 LUFS: non copre una voce normale


def scrivi(percorso: Path, **tempi) -> Path:
    """Salva l'audio in WAV 16 bit stereo a 48 kHz."""
    y = sintetizza(**tempi)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(percorso, SR, (y * 32767).astype(np.int16))
    return percorso
