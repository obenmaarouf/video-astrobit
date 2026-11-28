"""Logo e lampo di Astrobit, ripresi dall'app (adellamaggiora/astrobit-app).

- `logo()`: stella a quattro punte con orbita inclinata, come `icons/logo.svg`; il quarto
  d'orbita in basso a destra passa davanti alla stella.
- `marchio()`: logo + "Astrobit" in corsivo, come l'intestazione dell'app (logo alto 1,05 em,
  distanza 0,28 em, centrati in verticale).
- `lampo()`: la stella colpita nel grafo dell'app (index.html, `flashes`): alone del colore del
  nodo che si gonfia e si spegne, punte di diffrazione a croce che svaniscono, nodo che cresce
  del 28 % al culmine.
"""
import numpy as np
from manim import (DEGREES, ITALIC, Arc, CapStyleType, Circle, Ellipse, Line, Text, VGroup,
                   VMobject)

from ruttobit.kit.theme import ORBIT, SPIKE, STAR, TEXT

# punta della stella nel viewBox 48x48 del logo: (x, y) con y verso il basso
_STELLA = [(24, 6), (25.4, 17), (31, 22.6), (42, 24), (31, 25.4), (25.4, 31), (24, 42),
           (22.6, 31), (17, 25.4), (6, 24), (17, 22.6), (22.6, 17), (24, 6)]


def logo(lato: float = 1.0) -> VGroup:
    """Logo dell'app largo `lato` unità (il viewBox 48x48). Parti: orbita, stella, orbita davanti."""
    u = lato / 48

    def p(x, y):
        return np.array([(x - 24) * u, (24 - y) * u, 0])

    stella = VMobject(fill_color=STAR, fill_opacity=1, stroke_width=0)
    pts = [p(*q) for q in _STELLA]
    for i in range(0, len(pts) - 1, 3):
        stella.add_cubic_bezier_curve(pts[i], pts[i + 1], pts[i + 2], pts[i + 3])
    spessore = 1.7 * u * 100                     # stroke_width di Manim: centesimi di unità
    orbita = Ellipse(width=42 * u, height=14.4 * u, stroke_color=ORBIT, stroke_width=spessore)
    davanti = Arc(radius=1, start_angle=-90 * DEGREES, angle=90 * DEGREES,
                  stroke_color=ORBIT, stroke_width=spessore)
    davanti.stretch(21 * u, 0, about_point=np.zeros(3)).stretch(7.2 * u, 1, about_point=np.zeros(3))
    davanti.set_cap_style(CapStyleType.ROUND)   # stroke-linecap="round" nel logo
    for o in (orbita, davanti):
        o.rotate(24 * DEGREES, about_point=np.zeros(3))
    return VGroup(orbita, stella, davanti)


def marchio(font_size: float = 110) -> VGroup:
    """Logo + "Astrobit" in corsivo, come l'intestazione dell'app. Parti: logo, nome."""
    nome = Text("Astrobit", font_size=font_size, slant=ITALIC, color=TEXT)
    a = nome[0]
    em = a.height / 0.683                          # altezza delle maiuscole di Latin Modern
    m = logo(1.05 * em)
    m.next_to(nome, direction=np.array([-1, 0, 0]), buff=0.28 * em)
    m.set_y(a.get_bottom()[1] + 0.32 * em)        # centro della riga, come align-items:center
    return VGroup(m, nome)


def _strati(livelli, a):
    """Opacità da dare a strati sovrapposti perché il totale segua i livelli (dal più esterno)."""
    out, c = [], 0.0
    for alfa in livelli:
        alfa *= a
        o = 0.0 if alfa <= c else 1 - (1 - alfa) / (1 - c)
        out.append(o)
        c = max(c, alfa)
    return out


def _alone(centro, R, colore, a, n: int = 48):
    """Gradiente radiale dell'alone (haloSprite dell'app: opacità 1, .62, .24, .07, 0 a 0, .18,
    .4, .68, 1 del raggio) approssimato con `n` dischi concentrici, dal più largo."""
    raggi = np.linspace(1, 0, n, endpoint=False)
    livelli = np.interp(raggi - 0.5 / n, [0, 0.18, 0.4, 0.68, 1], [1, 0.62, 0.24, 0.07, 0])
    return VGroup(*[Circle(radius=R * f, stroke_width=0, fill_color=colore, fill_opacity=o)
                    .move_to(centro) for f, o in zip(raggi, _strati(livelli, a))])


def _punte(centro, L, a):
    """Due bracci a croce più luminosi al centro (spikeSprite dell'app)."""
    g = VGroup()
    for d in (np.array([1, 0, 0]), np.array([0, 1, 0])):
        for f, o in zip((1.0, 0.62, 0.3, 0.1), _strati((0.06, 0.3, 0.75, 1.0), a)):
            g.add(Line(centro - d * L * f, centro + d * L * f, color=SPIKE, stroke_width=4,
                       stroke_opacity=o))
    return g


def lampo(centro, raggio: float, v: float, colore: str = STAR, forza: float = 1.0) -> VGroup:
    """Lampo del nodo colpito all'istante v (da 0 a 1); `raggio` è il raggio del nodo.

    Come nell'app: bump = sin(pi * min(1, 1.15 v)); alone 0,75 * bump, punte 0,85 * (1 - v);
    il nodo cresce di 0,28 * bump (lo scala chi lo usa, con `crescita(v)`). Nell'app alone e
    punte misurano 3,6 r + 8 px e 5 r + 14 px: per un nodo tipico (r = 4 px) circa 5,5 r e
    8,5 r, le proporzioni usate qui."""
    bump = np.sin(np.pi * min(1.0, v * 1.15))
    return VGroup(_alone(centro, raggio * 5.5, colore, 0.75 * bump * forza),
                  _punte(centro, raggio * 8.5, 0.85 * (1 - v) * forza))


def crescita(v: float, forza: float = 1.0) -> float:
    """Fattore di scala del nodo durante il lampo."""
    return 1 + 0.28 * np.sin(np.pi * min(1.0, v * 1.15)) * forza
