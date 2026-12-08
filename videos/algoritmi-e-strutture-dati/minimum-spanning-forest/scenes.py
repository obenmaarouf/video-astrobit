"""Scene che mostrano estratti letterali dal progetto C del laboratorio."""

import json
from pathlib import Path

from manim import DOWN, LEFT, FadeIn, Scene, Text, VGroup

from ruttobit.kit.theme import ACCENT, MUTED, TEXT

EXCERPTS = json.loads(Path(__file__).with_name("source_excerpts.json").read_text(encoding="utf-8"))


class SourceScene(Scene):
    """Titolo, percorso e righe originali. Il montaggio imposta i tempi in video.yaml."""

    hold_seconds = 3.0

    def construct(self):
        excerpt = EXCERPTS[type(self).__name__]
        title = Text(excerpt["title"], font_size=42, color=TEXT)
        source = Text(
            f"{excerpt['file']} · righe {excerpt['first']}–{excerpt['last']}",
            font="Latin Modern Mono", font_size=25, color=MUTED,
        )
        lines = VGroup()
        for number, line in enumerate(excerpt["text"].splitlines(), excerpt["first"]):
            color = ACCENT if number in excerpt["focus"] else TEXT
            lines.add(Text(
                f"{number:3d}  {line}", font="Latin Modern Mono", font_size=27,
                disable_ligatures=True, color=color,
            ))
        lines.arrange(DOWN, aligned_edge=LEFT, buff=0.11)
        if lines.width > 12.6:
            lines.scale_to_fit_width(12.6)
        if lines.height > 5.3:
            lines.scale_to_fit_height(5.3)
        panel = VGroup(title, source, lines).arrange(DOWN, aligned_edge=LEFT, buff=0.29)
        panel.to_edge(LEFT, buff=0.8)
        self.add(title, source)
        self.play(FadeIn(lines), run_time=0.25)
        self.wait(self.hold_seconds)


class StrutturaGrafo(SourceScene):
    pass


class OpzioniCLI(SourceScene):
    pass


class LetturaGrafo(SourceScene):
    pass


class InserimentoHash(SourceScene):
    pass


class ListeAdiacenza(SourceScene):
    pass


class OrdinaVicini(SourceScene):
    pass


class MergeSort(SourceScene):
    pass


class MakeSet(SourceScene):
    pass


class PathCompression(SourceScene):
    pass


class RadiciUguali(SourceScene):
    pass


class UnionByRank(SourceScene):
    pass


class OrdinaArchi(SourceScene):
    pass


class Kruskal(SourceScene):
    pass
