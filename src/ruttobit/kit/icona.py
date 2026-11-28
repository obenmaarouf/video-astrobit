"""Icona del canale Astrobit (800x800): il logo dell'app, stella e orbita, acceso come le stelle
più collegate del grafo (alone e punte di diffrazione), su un cielo di stelle tenui.
YouTube la ritaglia a cerchio: tutto il contenuto sta nel cerchio inscritto.

    manim -qh -s --resolution 800,800 src/ruttobit/kit/icona.py Icona
"""
import random

import numpy as np
from manim import Dot, Scene, VGroup, config

from ruttobit.kit.logo import _alone, _punte, logo
from ruttobit.kit.theme import ACCENT, MUTED, STAR, TEXT

config.frame_width = 8
config.frame_height = 8


class Icona(Scene):
    def construct(self):
        rng = random.Random(5)
        cielo = VGroup()
        while len(cielo) < 46:
            p = np.array([rng.uniform(-3.6, 3.6), rng.uniform(-3.6, 3.6), 0])
            if 0.9 < np.linalg.norm(p) < 3.7:
                cielo.add(Dot(p, radius=rng.uniform(0.012, 0.035),
                              color=rng.choice([TEXT, MUTED, ACCENT]),
                              fill_opacity=rng.uniform(0.35, 0.8)))
        m = logo(5.0)
        # alone e punte delle stelle-hub dell'app, un po' più forti per leggersi da piccola
        self.add(cielo, _alone(np.zeros(3), 3.2, STAR, 0.85), _punte(np.zeros(3), 3.2, 0.8), m)
