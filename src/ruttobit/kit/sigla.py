"""Sigla Astrobit (7 s, la stessa in tutti i video).

Un razzo vola verso destra attraverso un universo 3D di formule, grafi e funzioni:
le formule vicine sfilano veloci, quelle lontane lente (parallasse), mentre la camera ruota
appena. Alla fine il razzo accelera fuori campo e compare il marchio dell'app Astrobit (logo +
"Astrobit" in corsivo); la stella del logo si accende come un nodo colpito nel grafo dell'app.
Colori, logo e lampo vengono dall'app (adellamaggiora/astrobit-app): vedi `ruttobit.kit.logo`.
Il clip ha anche l'audio (`ruttobit.kit.sigla_audio`), che il montaggio mescola alla voce.
"""
import random
from pathlib import Path

import numpy as np
from manim import (DEGREES, PI, RIGHT, Dot, FadeIn, Line, MathTex, Polygon, ThreeDScene,
                   ValueTracker, VGroup, VMobject, config, linear, rate_functions, smooth)

from ruttobit.kit import sigla_audio
from ruttobit.kit.logo import crescita, lampo, marchio
from ruttobit.kit.theme import (ACCENT, BG, BLUE, CONCETTO, DEFINIZIONE, EDGE, METODO, MUTED,
                                ORANGE, STAR, TEORIA, TEXT)

FORMULE = [
    r"e^{i\pi}+1=0", r"\sum_{i=1}^{n} i=\frac{n(n+1)}{2}", r"A\subseteq B", r"O(n\log n)",
    r"\forall x\,\exists y\;P(x,y)", r"P\overset{?}{=}NP", r"\lambda x.\,x",
    r"\neg(p\land q)\equiv\neg p\lor\neg q", r"\int_0^1 x^2\,dx=\tfrac13", r"\binom{n}{k}",
    r"\log_2 n", r"\{x\mid P(x)\}", r"f\colon A\to B", r"T(n)=2T(n/2)+n", r"|A|=n",
    r"\nabla f", r"\vdash\varphi", r"\mathbb{N}\subset\mathbb{Z}\subset\mathbb{R}",
    r"\pi_{A}(\sigma_{B>0}R)", r"x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)}", r"\det(A)\neq0",
    r"G=(V,E)", r"\texttt{0101\,1010}", r"\langle u,v\rangle", r"a\equiv b\pmod m",
    r"\max\ c^{T}x", r"\exists!\,x",
]
COLORI = [TEXT, TEXT, TEXT, ACCENT, ACCENT, MUTED, TEORIA, METODO]
TIPI = [DEFINIZIONE, CONCETTO, TEORIA, METODO]     # colori dei nodi nel grafo dell'app

FOCALE = 20.0       # distanza focale della camera 3D
FONDO = 32.0        # profondità massima delle formule
VEL = 5.0           # velocità di crociera (unità al secondo)

# Tempi della sigla (secondi), condivisi con l'audio (kit/sigla_audio.py)
CROCIERA = 3.3      # il razzo vola tra le formule
USCITA = 0.8        # accelera ed esce a destra
NOME = 0.9          # compare il marchio
ATTESA = 0.6        # silenzio prima del lampo
LAMPO = 0.75        # la stella si accende
CODA = 0.85         # marchio fermo fino alla fine
T_USCITA = CROCIERA
T_NOME = T_USCITA + USCITA
T_LAMPO = T_NOME + NOME + ATTESA
DURATA = T_LAMPO + LAMPO + CODA
TILT = np.array([0, -1, 0])   # asse per inclinare il razzo nel piano xz


def _nodi_archi(nodi, archi, rng):
    """Grafo nel piano xy come nell'app: fili tenui, nodi colorati per tipo con un alone."""
    g = VGroup(*[Line(nodi[a], nodi[b], color=EDGE, stroke_width=3) for a, b in archi])
    for p in nodi:
        c = rng.choice(TIPI)
        g.add(Dot(p, radius=0.2, color=c, fill_opacity=0.18), Dot(p, radius=0.09, color=c))
    return g


def grafo(rng):
    """Grafo non orientato con 5-6 nodi su un cerchio deformato."""
    n = rng.choice([5, 6])
    nodi = [np.array([np.cos(2 * PI * i / n + rng.uniform(-.3, .3)) * rng.uniform(0.7, 1.0),
                      np.sin(2 * PI * i / n + rng.uniform(-.3, .3)) * rng.uniform(0.5, 0.8), 0])
            for i in range(n)]
    archi = [(i, (i + 1) % n) for i in range(n)] + [(0, 2), (1, n - 2)]
    return _nodi_archi(nodi, archi, rng)


def albero(rng):
    """Albero binario a tre livelli."""
    nodi = [np.array([0, 0.8, 0]), np.array([-0.8, 0.1, 0]), np.array([0.8, 0.1, 0]),
            np.array([-1.2, -0.6, 0]), np.array([-0.4, -0.6, 0]), np.array([0.4, -0.6, 0]),
            np.array([1.2, -0.6, 0])]
    archi = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    return _nodi_archi(nodi, archi, rng)


def curva(rng):
    """Grafico di una funzione con i suoi assi."""
    assi = VGroup(Line([-1.3, -0.7, 0], [1.4, -0.7, 0], color=MUTED, stroke_width=2),
                  Line([-1.2, -0.8, 0], [-1.2, 0.9, 0], color=MUTED, stroke_width=2))
    f = rng.choice([lambda x: 0.5 * np.sin(2.4 * x), lambda x: 0.35 * x ** 2 - 0.5,
                    lambda x: 0.6 * np.tanh(2 * x)])
    c = VMobject(stroke_color=rng.choice([ACCENT, TEORIA, METODO]), stroke_width=4)
    c.set_points_smoothly([np.array([x, f(x) + 0.05, 0]) for x in np.linspace(-1.1, 1.3, 30)])
    c.set_fill(opacity=0)                        # linea aperta: niente riempimento
    return VGroup(assi, c)


def _p(*pts):
    return [np.array([x, 0, z]) for x, z in pts]


def razzo() -> VGroup:
    """Profilo del razzo nel piano xz (muso verso +x), visto di lato."""
    corpo = VMobject(fill_color=TEXT, fill_opacity=1, stroke_color=ACCENT, stroke_width=2)
    corpo.set_points_smoothly(_p((-1.1, 0.34), (0.3, 0.42), (1.0, 0.25), (1.45, 0),
                                 (1.0, -0.25), (0.3, -0.42), (-1.1, -0.34), (-1.1, 0.34)))
    punta = Polygon(*_p((0.95, 0.27), (1.45, 0), (0.95, -0.27), (1.05, 0)),
                    fill_color=ACCENT, fill_opacity=1, stroke_width=0)
    pinna_su = Polygon(*_p((-1.1, 0.3), (-0.45, 0.36), (-1.25, 0.95)),
                       fill_color=ACCENT, fill_opacity=1, stroke_width=0)
    pinna_giu = Polygon(*_p((-1.1, -0.3), (-0.45, -0.36), (-1.25, -0.95)),
                        fill_color=ACCENT, fill_opacity=1, stroke_width=0)
    ugello = Polygon(*_p((-1.1, 0.22), (-1.3, 0.3), (-1.3, -0.3), (-1.1, -0.22)),
                     fill_color=MUTED, fill_opacity=1, stroke_width=0)
    oblo = Dot(radius=0.17, color=BG).rotate(PI / 2, RIGHT).move_to([0.35, -0.01, 0.02])
    vetro = Dot(radius=0.12, color=BLUE).rotate(PI / 2, RIGHT).move_to([0.35, -0.02, 0.02])
    return VGroup(pinna_su, pinna_giu, ugello, corpo, punta, oblo, vetro)


def fiamma(k: float) -> VGroup:
    """Fiamma dietro l'ugello (in coordinate del razzo); k la allunga o accorcia."""
    def tri(L, h, c, o):
        return Polygon(np.array([-1.3, 0.01, h]), np.array([-1.3 - L * k, 0.01, 0]),
                       np.array([-1.3, 0.01, -h]), fill_color=c, fill_opacity=o, stroke_width=0)
    return VGroup(tri(1.5, 0.26, ORANGE, 0.9), tri(1.0, 0.17, STAR, 0.95),
                  tri(0.55, 0.09, TEXT, 1))


class Sigla(ThreeDScene):
    def construct(self):
        # audio sintetizzato sugli stessi tempi: rombo e carillon, swish all'uscita, plin sul lampo
        wav = sigla_audio.scrivi(Path(config.media_dir) / "audio" / "sigla.wav", durata=DURATA,
                                 t_uscita=T_USCITA, t_nome=T_NOME, t_lampo=T_LAMPO)
        self.add_sound(str(wav))
        rng = random.Random(3)
        # di lato e appena dall'alto: il razzo si vede di profilo, le formule hanno profondità
        self.set_camera_orientation(phi=82 * DEGREES, theta=-90 * DEGREES, zoom=1.0,
                                    focal_distance=FOCALE)
        t = ValueTracker(0)        # distanza percorsa
        vel = ValueTracker(VEL)
        luce = ValueTracker(1)     # dissolvenza globale dell'universo

        def semilargh(y):          # mezza larghezza visibile alla profondità y, più un margine
            return 7.4 * (FOCALE + y) / FOCALE + 3

        def in_volo(mob, x0, y, z):
            # opacità di partenza di ogni pezzo: la profondità e la dissolvenza la moltiplicano
            base = [(sub, sub.get_fill_opacity(), sub.get_stroke_opacity())
                    for sub in mob.get_family()]

            def upd(m):
                L = semilargh(y)
                x = (x0 - t.get_value() + L) % (2 * L) - L
                m.move_to([x, y, z])
                a = np.interp(y, [-6, -3, 6, FONDO + 15], [0.0, 0.55, 1.0, 0.15])
                a *= luce.get_value()
                for sub, fo, so in base:
                    sub.set_fill(opacity=fo * a, family=False)
                    sub.set_stroke(opacity=so * a, family=False)
            mob.add_updater(upd)
            upd(mob)

        formule = FORMULE[:]
        rng.shuffle(formule)
        mondo = VGroup()
        posti = []
        figure = [MathTex(tex, color=rng.choice(COLORI)).scale(rng.uniform(0.8, 1.3))
                  for tex in formule]
        figure += [grafo(rng), grafo(rng), albero(rng), curva(rng), curva(rng)]
        rng.shuffle(figure)
        for m in figure:
            m.rotate(PI / 2, RIGHT)                      # rivolta verso la camera
            # posizione a caso, scartando quelle che si sovrapporrebbero a una formula
            # alla stessa profondità (che si muove insieme a lei) o alla rotta del razzo
            for _ in range(200):
                y = rng.uniform(-3, FONDO)
                k = semilargh(y) / semilargh(0)          # scala apparente a quella profondità
                z = rng.uniform(-0.5, 0.5) * semilargh(y) * 0.56
                x0 = rng.uniform(-30, 30)
                if y < 6 and abs(z) < 2.4:
                    continue
                if all(abs(y - y2) > 3 or abs(z - z2) > 1.3 * k or abs(x0 - x2) > 6 * k
                       for x2, y2, z2 in posti):
                    break
            posti.append((x0, y, z))
            m.set_z_index(2 if y < 0 else 0)            # davanti o dietro al razzo
            in_volo(m, x0, y, z)
            mondo.add(m)
        for _ in range(150):
            y = rng.uniform(0, FONDO + 15)
            d = Dot(radius=rng.uniform(0.02, 0.05), color=rng.choice([TEXT, MUTED, ACCENT]))
            d.rotate(PI / 2, RIGHT)
            in_volo(d, rng.uniform(-30, 30), y, rng.uniform(-0.6, 0.6) * semilargh(y) * 0.56)
            mondo.add(d)

        x_razzo = ValueTracker(-0.6)

        def posa(m, base):
            z = 0.12 * np.sin(1.7 * t.get_value() / VEL)
            m.become(base.copy().rotate(8 * DEGREES, axis=TILT, about_point=np.zeros(3))
                     .shift([x_razzo.get_value(), 0, z]))
            m.set_z_index(1)

        base_r = razzo()
        r = base_r.copy()
        r.add_updater(lambda m: posa(m, base_r))
        f = fiamma(1)
        f.add_updater(lambda m: posa(m, fiamma(1 + 0.22 * np.sin(31 * t.get_value() / VEL))))

        mondo.add_updater(lambda m, dt: t.increment_value(vel.get_value() * dt))
        r.set_z_index(1)
        f.set_z_index(1)
        self.add(mondo, f, r)

        self.begin_ambient_camera_rotation(rate=0.05)
        self.wait(CROCIERA)

        # il razzo accelera ed esce a destra; l'universo sfila più veloce
        self.play(x_razzo.animate.set_value(16), vel.animate.set_value(26),
                  run_time=USCITA, rate_func=rate_functions.ease_in_cubic)
        self.remove(f, r)
        self.stop_ambient_camera_rotation()

        # marchio dell'app (logo + nome), fisso nell'inquadratura
        m = marchio(110).move_to([0.0, 0.0, 0.0])
        self.add_fixed_in_frame_mobjects(m)
        self.remove(m)
        self.play(FadeIn(m, shift=np.array([0, 0.15, 0])),
                  luce.animate.set_value(0.12), vel.animate.set_value(3),
                  run_time=NOME, rate_func=smooth)
        self.wait(ATTESA)

        # la stella del logo si accende come un nodo colpito nel grafo dell'app
        stella = m[0][1]
        base_s = stella.copy()
        centro = stella.get_center()
        raggio = 0.2 * m[0].width                  # il «nodo»: il cuore della stella
        v = ValueTracker(0)
        luce_s = lampo(centro, raggio, 0)
        luce_s.add_updater(lambda g: g.become(lampo(centro, raggio, v.get_value())))
        stella.add_updater(lambda s_: s_.become(base_s.copy().scale(crescita(v.get_value()))))
        self.add_fixed_in_frame_mobjects(luce_s)
        luce_s.set_z_index(4)
        m.set_z_index(5)                           # come nell'app: il nodo sopra al suo lampo
        self.play(v.animate.set_value(1), run_time=LAMPO, rate_func=linear)
        stella.clear_updaters()
        luce_s.clear_updaters()
        self.remove(luce_s)
        self.wait(CODA)
