"""Scene del video "Insiemi". I tempi (secondi) sono relativi all'inizio di ogni animazione,
che parte sul parlato indicato in video.yaml (vedi transcript.txt)."""
from manim import (BOLD, DOWN, ITALIC, LEFT, RIGHT, UP, Circle, Create, Dot, Ellipse, FadeIn, Square, Text,
                   VGroup, Write)

from ruttobit.kit.theme import ACCENT, BLUE, GREEN, Indicate, MUTED, ORANGE, title
from ruttobit.kit.timing import TimedScene


def make_set(items, font_size: int = 44, name: str | None = None, color=None):
    """Insieme scritto in forma estensionale, es. { a, b, c }.

    Restituisce (testo, elementi): `elementi` sono i glifi dei singoli elementi, per evidenziarli.
    Con `name` premette "name = "; `color` colora gli elementi (parentesi e nome restano nel testo).
    Un solo Text, così virgole e parentesi stanno sulla linea di base del carattere.
    """
    s = f"{name} = {{ " if name else "{ "
    spans = []
    for i, it in enumerate(items):
        if i:
            s += ", "
        start = len(s)       # senza legature c'è un sottooggetto per carattere, spazi compresi
        s += str(it)
        spans.append((start, len(s)))
    s += " }"
    txt = Text(s, font_size=font_size, disable_ligatures=True)
    assert len(txt) == len(s), s
    elems = [txt[a:b] for a, b in spans]
    if color:
        for e in elems:
            e.set_color(color)
    return txt, elems


class Definizione(TimedScene):
    """Durata ~17 s: collezione di elementi di qualunque tipo."""

    def construct(self):
        titolo = title("Insieme", font_size=60)
        sotto = Text("una collezione di elementi", font_size=36, color=MUTED).next_to(titolo, DOWN)
        self.run(Write(titolo), run_time=1)
        self.run(FadeIn(sotto), run_time=1)
        insieme = Ellipse(width=9, height=4.6, color=ACCENT).shift(DOWN * 0.8)
        self.run(Create(insieme), run_time=1.5)

        numeri = VGroup(Text("3", font_size=48), Text("π", font_size=48), Text("−7", font_size=48))
        numeri.arrange(RIGHT, buff=0.7).move_to(insieme.get_center() + UP * 1.1)
        oggetti = VGroup(Square(0.6, color=ORANGE, fill_opacity=0.5), Circle(0.35, color=GREEN, fill_opacity=0.5))
        oggetti.arrange(RIGHT, buff=0.7).move_to(insieme.get_center() + DOWN * 0.1 + LEFT * 2.3)
        stringhe = Text("'ciao'", font_size=44).move_to(insieme.get_center() + DOWN * 0.1 + RIGHT * 2.2)
        colori = VGroup(Dot(color=BLUE, radius=0.25), Dot(color=ORANGE, radius=0.25), Dot(color=GREEN, radius=0.25))
        colori.arrange(RIGHT, buff=0.4).move_to(insieme.get_center() + DOWN * 1.4)

        self.at(9.5)
        self.run(FadeIn(numeri), FadeIn(oggetti), run_time=1.2)
        self.at(13.1)
        self.run(FadeIn(stringhe), FadeIn(colori), run_time=1.2)
        self.at(17)


class Uguaglianza(TimedScene):
    """Durata ~11 s: stessi elementi, ordine e ripetizioni non contano."""

    def construct(self):
        a, ea = make_set([1, 2, 3], name="A")
        b, eb = make_set([3, 1, 2], name="B")
        uguale = Text("=", font_size=60)
        riga = VGroup(a, uguale, b).arrange(RIGHT, buff=0.7).shift(UP * 1.2)
        self.at(1)
        self.run(Write(riga), run_time=1.8)
        self.at(4.3)
        nota1 = Text("l'ordine non conta", font_size=36, color=ACCENT).next_to(riga, DOWN, buff=0.8)
        self.run(FadeIn(nota1), run_time=0.8)
        self.run(*[Indicate(e) for e in ea + eb], run_time=1.2)
        self.at(8)
        c, _ = make_set([1, 2, 2, 3], name="C")
        c.next_to(nota1, DOWN, buff=0.8).align_to(a, LEFT)
        nota2 = Text("le ripetizioni non contano", font_size=36, color=ACCENT)
        self.run(Write(c), run_time=1.2)
        nota2.next_to(c, RIGHT, buff=0.7)
        self.run(FadeIn(nota2), run_time=0.8)
        self.at(11)


class DueModi(TimedScene):
    """Durata ~30 s: definizione estensionale e intensionale."""

    def construct(self):
        titolo = title("Due modi per definire un insieme", font_size=48)
        self.run(Write(titolo), run_time=1.5)

        est = Text("Estensionale", font_size=42, color=BLUE).move_to(LEFT * 3.4 + UP * 1.6)
        est2 = Text("elenco degli elementi", font_size=30, color=MUTED).next_to(est, DOWN, buff=0.3)
        self.at(3)
        self.run(Write(est), run_time=1.2)
        self.at(5.6)
        self.run(FadeIn(est2), run_time=0.8)
        f1, _ = make_set(["a", "b", "c"], name="X", font_size=40)
        f1.next_to(est2, DOWN, buff=0.9)
        self.at(12)
        self.run(Write(f1), run_time=1.5)

        inten = Text("Intensionale", font_size=42, color=GREEN).move_to(RIGHT * 3.4 + UP * 1.6)
        inten2 = Text("per proprietà", font_size=30, color=MUTED).next_to(inten, DOWN, buff=0.3)
        self.at(15.5)
        self.run(Write(inten), run_time=1.2)
        self.run(FadeIn(inten2), run_time=0.6)
        f2 = Text("X = { x | P(x) }", font_size=40).next_to(inten2, DOWN, buff=0.9)
        self.at(17.8)
        self.run(Write(f2), run_time=1.5)
        self.at(23.8)
        p = Text("P(x): x è pari", font_size=34, color=ACCENT).next_to(f2, DOWN, buff=0.6)
        self.run(FadeIn(p), run_time=0.8)
        self.at(26.7)
        es, _ = make_set([2, 4, 6, "…"], font_size=40, name="X")
        es.next_to(p, DOWN, buff=0.6)
        self.run(Write(es), run_time=1.3)
        self.at(30)


class Cardinalita(TimedScene):
    """Durata ~12 s: numero di elementi distinti."""

    def construct(self):
        titolo = title("Cardinalità")
        self.run(Write(titolo), run_time=1)
        s, el = make_set(["a", "b", "c", "d"], name="A")
        s.shift(UP * 0.6)
        self.at(1)
        self.run(Write(s), run_time=1.3)
        self.at(3.5)
        numeri = []
        for i, e in enumerate(el, start=1):
            n = Text(str(i), font_size=34, color=ACCENT).next_to(e, DOWN, buff=0.35)
            numeri.append(n)
            self.run(FadeIn(n), Indicate(e), run_time=0.7)
        self.at(7)
        card = Text("|A| = 4", font_size=52, color=ACCENT).next_to(s, DOWN, buff=1.2)
        self.run(Write(card), run_time=1)
        self.at(10)
        nota = Text("si contano gli elementi distinti", font_size=34, color=MUTED).to_edge(DOWN, buff=0.8)
        self.run(FadeIn(nota), run_time=0.8)
        self.at(12)


class Sottoinsieme(TimedScene):
    """Durata ~25 s: sottoinsieme e sottoinsieme proprio."""

    def construct(self):
        titolo = title("Sottoinsieme")
        self.run(Write(titolo), run_time=1)

        B = Ellipse(width=6.4, height=4.2, color=BLUE).shift(LEFT * 3.2 + DOWN * 0.5)
        A = Ellipse(width=3.0, height=2.0, color=GREEN).move_to(B.get_center() + LEFT * 0.6)
        etB = Text("B", font_size=40, color=BLUE).move_to(B.get_center() + RIGHT * 1.9 + UP * 1.35)
        etA = Text("A", font_size=40, color=GREEN).move_to(A.get_center() + UP * 0.55)
        in_a = [Text("1", font_size=36).move_to(A.get_center() + LEFT * 0.5 + DOWN * 0.2),
                Text("2", font_size=36).move_to(A.get_center() + RIGHT * 0.5 + DOWN * 0.2)]
        fuori = [Text("3", font_size=36).move_to(B.get_center() + RIGHT * 2.0 + UP * 0.3),
                 Text("4", font_size=36).move_to(B.get_center() + RIGHT * 1.7 + DOWN * 1.0)]
        self.at(2)
        self.run(Create(B), FadeIn(etB), run_time=1.2)
        self.run(Create(A), FadeIn(etA), *[FadeIn(e) for e in in_a + fuori], run_time=1.2)

        regola = Text("A ⊆ B", font_size=60, color=ACCENT).move_to(RIGHT * 3.4 + UP * 1.2)
        sub = Text("ogni elemento di A sta anche in B", font_size=28, color=MUTED).next_to(regola, DOWN, buff=0.4)
        self.at(5)
        self.run(Write(regola), run_time=1)
        self.at(7.8)
        self.run(FadeIn(sub), *[Indicate(e) for e in in_a], run_time=1.5)

        proprio = Text("A ⊂ B  se  A ⊆ B  e  A ≠ B", font_size=32, color=ORANGE).next_to(sub, DOWN, buff=1.0)
        etic = Text("sottoinsieme proprio", font_size=28, color=MUTED).next_to(proprio, DOWN, buff=0.3)
        self.at(10.6)
        self.run(Write(proprio), run_time=1.5)
        self.run(FadeIn(etic), run_time=0.6)

        uguali = Text("ma A ⊆ B vale anche se A = B", font_size=30, color=ACCENT).next_to(etic, DOWN, buff=0.9)
        self.at(16.2)
        self.run(Write(uguali), run_time=1.5)
        self.at(24)


class Titolo(TimedScene):
    """Durata ~5 s: apertura per la versione senza viso."""

    def construct(self):
        t = Text("Insiemi", font_size=96, slant=ITALIC)
        sotto = Text("Fondamenti di Informatica", font_size=38, color=ACCENT).next_to(t, DOWN, buff=0.5)
        self.run(Write(t), run_time=1.2)
        self.run(FadeIn(sotto), run_time=0.8)
        self.at(4.9)


class Riepilogo(TimedScene):
    """Durata ~22 s: i quattro punti, sul riepilogo parlato."""

    def construct(self):
        titolo = title("Riepilogo", font_size=56)
        self.run(Write(titolo), run_time=1)
        # (concetto, resto della riga, istante, colore del concetto)
        righe = [
            ("Insieme", ": una collezione di elementi", 2.7, BLUE),
            ("Due modi", " per descriverlo: estensionale e intensionale", 7.0, GREEN),
            ("Cardinalità", ": il numero di elementi distinti", 11.8, ACCENT),
            ("Sottoinsieme", ": A ⊆ B, ogni elemento di A sta in B", 16.5, ORANGE),
        ]
        gruppo = VGroup(*[Text(k + r, font_size=34, t2c={k: c}, t2w={k: BOLD}) for k, r, _, c in righe])
        gruppo.arrange(DOWN, aligned_edge=LEFT, buff=0.7).shift(DOWN * 0.4)
        for (_, _, quando, _), r in zip(righe, gruppo):
            self.at(quando)
            self.run(FadeIn(r, shift=RIGHT * 0.3), run_time=0.8)
        self.at(22.4)
