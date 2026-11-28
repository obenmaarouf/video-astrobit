"""Componenti Manim riusabili per gli schedule delle transazioni.

Si importano dalle scene di un video:

    from ruttobit.kit.schedule import SchedulePlayer

    class MiaScena(SchedulePlayer):
        title = "..."
        def construct(self):
            self.setup_board()
            a = self.op("T1", 0, "r(x) = 3")
            b = self.op("T2", 1, "w(x) = 4", new_x=4)
            self.conflict(a, b, "conflitto r-w")

Usano solo Text e forme (niente LaTeX), con il tema Astrobit: T1 in blu, T2 in verde, conflitti e
anomalie in arancione, il valore di x nel colore d'accento. Le scene specifiche di ogni video si
scrivono dopo la registrazione, componendo questi blocchi in base a quello che è stato detto.
"""
from manim import (DOWN, Create, FadeIn, Line, Rectangle, Scene, SurroundingRectangle, Text,
                   Transform, VGroup, Write)

from .theme import ACCENT, BLUE, BORDER, GREEN, MUTED, ORANGE, TEXT, title

LANE_Y = {"T1": 1.4, "T2": 0.0}
LANE_COLOR = {"T1": BLUE, "T2": GREEN}   # ogni transazione ha il suo colore
CONFLICT = ORANGE
COL_W = 2.3
X0 = -4.6


class SchedulePlayer(Scene):
    """Due corsie (T1, T2) su un asse dei tempi e il valore corrente di x."""

    x_init = 3
    title = ""

    def setup_board(self):
        self.title_mob = title(self.title, font_size=40)
        self.play(Write(self.title_mob))
        self.lanes = {}
        for name, y in LANE_Y.items():
            label = Text(name, font_size=30, color=LANE_COLOR[name]).move_to([-6.2, y, 0])
            line = Line([-5.6, y - 0.55, 0], [6.4, y - 0.55, 0], stroke_width=2, color=BORDER)
            self.lanes[name] = VGroup(label, line)
            self.play(FadeIn(self.lanes[name]), run_time=0.4)
        self.xbox = self._xbox(self.x_init)
        self.play(FadeIn(self.xbox))

    def _xbox(self, value):
        box = Rectangle(width=2.2, height=0.9, color=ACCENT)
        txt = Text(f"x = {value}", font_size=32, color=ACCENT)
        return VGroup(box, txt).move_to([0, -1.9, 0])

    def op(self, lane, col, label, new_x=None, color=None):
        """Aggiunge un'operazione sulla corsia (nel colore della transazione, se `color` manca);
        se `new_x` è dato aggiorna il valore di x."""
        color = color or LANE_COLOR[lane]
        pos = [X0 + col * COL_W, LANE_Y[lane], 0]
        box = Rectangle(width=2.0, height=0.8, color=color, fill_opacity=0.25).move_to(pos)
        txt = Text(label, font_size=26, color=TEXT).move_to(pos)
        self.play(Create(box), Write(txt), run_time=0.7)
        if new_x is not None:
            self.set_x(new_x)
        return VGroup(box, txt)

    def set_x(self, value):
        self.play(Transform(self.xbox, self._xbox(value)), run_time=0.5)

    def highlight(self, *ops, color=CONFLICT):
        """Cornice attorno a una o più operazioni."""
        frames = [SurroundingRectangle(o, color=color, buff=0.1) for o in ops]
        self.play(*[Create(f) for f in frames], run_time=0.5)
        return frames

    def conflict(self, op_a, op_b, label=None, color=CONFLICT):
        """Evidenzia un conflitto tra due operazioni: cornici e linea che le collega."""
        self.highlight(op_a, op_b, color=color)
        link = Line(op_a.get_bottom(), op_b.get_top(), color=color, stroke_width=4)
        self.play(Create(link), run_time=0.5)
        if label:
            txt = Text(label, font_size=24, color=color).next_to(op_b, DOWN, buff=0.2)
            self.play(Write(txt), run_time=0.4)
        return link

    def caption(self, text, color=CONFLICT, wait=2):
        cap = Text(text, font_size=34, color=color).to_edge(DOWN)
        self.play(Write(cap))
        self.wait(wait)
        return cap


__all__ = ["SchedulePlayer", "ACCENT", "BLUE", "CONFLICT", "GREEN", "LANE_COLOR", "MUTED", "ORANGE",
           "TEXT"]
