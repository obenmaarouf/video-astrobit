"""Tema Astrobit per Manim: sfondo, colori e Latin Modern come predefiniti.

Si applica da solo importando qualunque modulo di `ruttobit.kit`. Le scene usano i colori da qui
(non quelli di Manim) e `title()` per i titoli, in corsivo come nell'app.
"""
import os
from functools import partial
from pathlib import Path

from manim import (ITALIC, UP, Indicate as _Indicate, MarkupText, MathTex, Paragraph,
                   SurroundingRectangle, Tex, TexTemplate, Text, config)

from ruttobit.brand import (ACCENT, BG, BLUE, BORDER, CONCETTO, DEFINIZIONE, EDGE, EDGE_HI,
                            FONT, GREEN, METODO, MUTED, ORANGE, ORBIT, SPIKE, STAR, SURFACE,
                            TEORIA, TEXT)

TEX_TEMPLATE = TexTemplate()
TEX_TEMPLATE.add_to_preamble(r"\usepackage[T1]{fontenc}" "\n" r"\usepackage{lmodern}")

# Indicate di Manim usa il giallo: qui l'accento del tema
Indicate = partial(_Indicate, color=ACCENT)


def apply() -> None:
    # va impostato prima che Pango carichi i caratteri, cioè prima del primo Text
    os.environ.setdefault("FONTCONFIG_FILE", str(Path(__file__).with_name("fonts.conf")))
    config.background_color = BG
    for cls in (Text, MarkupText, Paragraph):
        cls.set_default(font=FONT, color=TEXT)
    for cls in (Tex, MathTex):
        cls.set_default(tex_template=TEX_TEMPLATE, color=TEXT)
    SurroundingRectangle.set_default(color=ACCENT)


def title(text: str, font_size: float = 52, **kwargs) -> Text:
    """Titolo in corsivo, in alto."""
    return Text(text, font_size=font_size, slant=ITALIC, **kwargs).to_edge(UP)


apply()

__all__ = ["ACCENT", "BG", "BLUE", "BORDER", "CONCETTO", "DEFINIZIONE", "EDGE", "EDGE_HI", "FONT",
           "GREEN", "Indicate", "METODO", "MUTED", "ORANGE", "ORBIT", "SPIKE", "STAR", "SURFACE",
           "TEORIA", "TEXT", "TEX_TEMPLATE", "apply", "title"]
