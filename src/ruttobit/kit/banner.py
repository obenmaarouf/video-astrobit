"""Banner del canale Astrobit (2560x1440): il marchio dell'app al centro di un universo come il
grafo dell'app (nodi colorati per tipo con alone, fili tenui, qualche filo acceso) e formule
lontane. YouTube mostra su ogni dispositivo solo la fascia centrale 1546x423: il marchio sta lì
dentro; ai lati e sopra/sotto (visibili su desktop e TV) c'è solo decorazione.

    manim -qk -s --resolution 2560,1440 src/ruttobit/kit/banner.py Banner
"""
import random

import numpy as np
from manim import Dot, Line, MathTex, Scene, VGroup, config

from ruttobit.kit.logo import _alone, _punte, marchio
from ruttobit.kit.sigla import FORMULE
from ruttobit.kit.theme import (ACCENT, CONCETTO, DEFINIZIONE, EDGE, EDGE_HI, METODO, MUTED,
                                TEORIA, TEXT)

config.frame_height = 8
config.frame_width = 8 * 2560 / 1440
W, H = config.frame_width / 2, config.frame_height / 2
SICURA = (8 * 1546 / 1440 / 2, 8 * 423 / 1440 / 2)     # mezza fascia visibile ovunque
TIPI = [DEFINIZIONE, CONCETTO, TEORIA, METODO]


def _libero(p, marg=0.3):
    """Fuori dalla fascia sicura (allargata di `marg`), che resta al marchio."""
    return abs(p[0]) > SICURA[0] + marg or abs(p[1]) > SICURA[1] + marg * 0.6


class Banner(Scene):
    def construct(self):
        rng = random.Random(11)
        # cielo di fondo
        cielo = VGroup(*[Dot([rng.uniform(-W, W), rng.uniform(-H, H), 0],
                             radius=rng.uniform(0.008, 0.025),
                             color=rng.choice([TEXT, MUTED, ACCENT]),
                             fill_opacity=rng.uniform(0.25, 0.7)) for _ in range(260)])

        # formule lontane, tenui, lontano dal marchio
        formule = VGroup()
        posti = []
        testi = FORMULE[:]
        rng.shuffle(testi)
        for tex in testi[:16]:
            for _ in range(300):
                p = np.array([rng.uniform(-W + 0.8, W - 0.8), rng.uniform(-H + 0.4, H - 0.4), 0])
                if _libero(p, 0.6) and all(np.linalg.norm((p - q) * [0.5, 1, 1]) > 1.1
                                           for q in posti):
                    break
            posti.append(p)
            formule.add(MathTex(tex, color=rng.choice([TEXT, ACCENT, MUTED]))
                        .scale(rng.uniform(0.45, 0.75)).set_opacity(rng.uniform(0.14, 0.26))
                        .move_to(p))

        # nodi del grafo: più fitti ai lati, nessuno sopra il marchio
        nodi = []
        for _ in range(4000):
            if len(nodi) == 70:
                break
            p = np.array([rng.uniform(-W + 0.2, W - 0.2), rng.uniform(-H + 0.2, H - 0.2), 0])
            if not _libero(p) or abs(p[0]) < rng.uniform(0, W) * 0.55:
                continue
            if all(np.linalg.norm(p - q) > 0.55 for q in nodi) and \
                    all(np.linalg.norm((p - q) * [0.5, 1, 1]) > 0.5 for q in posti):
                nodi.append(p)
        archi = set()
        for i, p in enumerate(nodi):
            vicini = sorted(range(len(nodi)), key=lambda j: np.linalg.norm(nodi[j] - p))[1:4]
            for j in vicini[:rng.choice([1, 2, 2, 3])]:
                tratto = [p + (nodi[j] - p) * u for u in np.linspace(0, 1, 12)]
                if np.linalg.norm(nodi[j] - p) < 1.9 and all(_libero(q, 0.1) for q in tratto):
                    archi.add((min(i, j), max(i, j)))
        grado = [sum(i in a for a in archi) for i in range(len(nodi))]
        accesi = set(rng.sample(sorted(archi), k=min(7, len(archi))))
        fili = VGroup(*[Line(nodi[a], nodi[b], color=EDGE_HI if (a, b) in accesi else EDGE,
                             stroke_width=2.4 if (a, b) in accesi else 2.2,
                             stroke_opacity=0.55 if (a, b) in accesi else 0.9)
                        for a, b in archi])
        stelle = VGroup()
        for p, g in zip(nodi, grado):
            c, r = rng.choice(TIPI), 0.035 + 0.018 * min(g, 4)
            stelle.add(_alone(p, r * 4, c, 0.5, n=16))
            if g >= 4:                                   # le più collegate: punte, come nell'app
                stelle.add(_punte(p, r * 5, 0.45))
            stelle.add(Dot(p, radius=r, color=c))

        m = marchio(150)
        m.scale_to_fit_width(2 * SICURA[0] * 0.8).move_to([0, 0, 0])
        stella = m[0][1]
        self.add(cielo, formule, fili, stelle,
                 _alone(stella.get_center(), 0.2 * m[0].width * 5.5, DEFINIZIONE, 0.6),
                 _punte(stella.get_center(), 0.2 * m[0].width * 8.5, 0.55), m)
