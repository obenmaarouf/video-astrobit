"""Scene del video "Affidabilità: UNDO e REDO" (solo voce, nessun presentatore).

Una scena per capitolo della traccia; ognuna parte sul parlato indicato in video.yaml e dura fino
al capitolo successivo, così lo schermo non resta mai vuoto. I tempi in `T` sono secondi relativi
all'inizio della scena, presi da transcript.txt / words.json. Gli schemi seguono gli appunti
(figura 1: memorie e log; figura 2: il bonifico nel tempo).
"""
import numpy as np
from manim import (DOWN, ITALIC, LEFT, RIGHT, UP, Arrow, Brace, Circle, Create,
                   DashedLine, FadeIn, FadeOut, Flash, GrowArrow, Line, MathTex, Rectangle,
                   ReplacementTransform, RoundedRectangle, SurroundingRectangle, Text, Transform,
                   VGroup, Write, config)

from ruttobit.kit.logo import marchio
from ruttobit.kit.sigla import Sigla as SiglaAstrobit
from ruttobit.kit.theme import (ACCENT, BLUE, BORDER, DEFINIZIONE, GREEN, MUTED, ORANGE,
                                SURFACE, TEXT)
from ruttobit.kit.timing import TimedScene

MONO = "Latin Modern Mono"
UNDO, REDO, CK = ORANGE, GREEN, MUTED          # colori della traccia
VAL = ACCENT                                   # valori BS/AS e formule

# Tempi in secondi dall'inizio di ogni scena, dalla registrazione (words.json); "fine" è l'inizio
# della scena successiva, così lo schermo non resta mai vuoto.
T: dict[str, dict[str, float]] = {
    "Apertura": {"titolo": 3.86, "sotto": 6.56, "fine": 14.0},
    "Gancio": {"click": 9.61, "corrente": 14.49, "riavvio": 16.83, "risposta": 25.11, "fine": 33.59},
    "Transazione": {"transazione": 3.92, "tutto": 17.44, "esiti": 43.4, "commit": 47.98, "abort": 55.5, "runtime": 70.8, "acid": 103.1, "fuori": 114.62, "ad": 118.58, "gestore": 126.64, "fine": 128.88},
    "RamDisco": {"disco": 18.26, "pagine": 25.02, "modifica": 25.78, "solo": 31.9, "scende": 33.32, "guasto": 42.48, "avanti": 60.1, "indietro": 84.4, "fine": 99.52},
    "Log": {"unico": 11.12, "inizio": 46.0, "modA": 48.4, "modB": 51.16, "commit": 53.72, "valori": 57.18, "fisico": 128.78, "logico": 133.5, "permanente": 159.6, "avanti": 184.08, "indietro": 186.46, "fine": 193.0},
    "Aggiornamenti": {"commit": 6.1, "ram": 66.6, "fisico": 76.96, "checkpoint": 88.4, "periodico": 92.76, "wal": 173.22, "tabella": 208.8, "fine": 224.0},
    "NelTempo": {"A": 11.34, "ck1": 14.84, "B": 24.1, "commit": 26.96, "ck2": 37.4, "guasto": 47.02, "rifare": 61.66, "allineato": 70.0, "fine": 73.1},
    "Riavvio": {"chiusa": 8.1, "procedura": 16.54, "passi": 25.82, "insiemi": 31.4, "indietro": 44.44, "avanti": 56.86, "bonifico": 65.84, "senza": 75.48, "spariscono": 82.36, "tante": 86.68, "riaperta": 100.52, "fine": 104.9},
    "Chiusura": {"logico": 7.12, "fisico": 11.44, "riavvio": 16.04, "prossimo": 27.68, "iscriviti": 39.5, "like": 45.34, "grazie": 48.18, "fine": 54.3},
}


def t(scena: str, chiave: str, default: float) -> float:
    return T.get(scena, {}).get(chiave, default)


# ---------------------------------------------------------------- componenti

def rec(s: str, color=TEXT, size: float = 26) -> Text:
    """Record del log in carattere monospaziato, come negli appunti."""
    return Text(s, font=MONO, font_size=size, color=color)


def etichetta(s: str, size: float = 26, color=MUTED, **kw) -> Text:
    return Text(s, font_size=size, color=color, **kw)


def salvadanaio(nome: str, valore: int, colore=BLUE) -> VGroup:
    """Conto corrente come salvadanaio: corpo, fessura, nome, saldo (indice 3)."""
    corpo = RoundedRectangle(corner_radius=0.4, width=2.6, height=1.9, stroke_color=colore,
                             stroke_width=4, fill_color=SURFACE, fill_opacity=1)
    fessura = Line(LEFT * 0.45, RIGHT * 0.45, color=colore, stroke_width=7)
    fessura.move_to(corpo.get_top() + DOWN * 0.28)
    nome_t = Text(nome, font_size=44, color=colore).next_to(corpo, UP, buff=0.2)
    saldo = Text(str(valore), font_size=50).move_to(corpo.get_center() + DOWN * 0.12)
    return VGroup(corpo, fessura, nome_t, saldo)


def nuovo_saldo(s: VGroup, valore: int) -> Text:
    return Text(str(valore), font_size=50).move_to(s[3])


def moneta() -> VGroup:
    c = Circle(radius=0.36, stroke_color=DEFINIZIONE, stroke_width=4, fill_color=DEFINIZIONE,
               fill_opacity=0.25)
    return VGroup(c, Text("100", font_size=24, color=DEFINIZIONE).move_to(c))


def riquadro(w: float, h: float, testo: str, colore=BORDER, size: float = 24) -> VGroup:
    """Cornice con etichetta in alto a sinistra, come le memorie della figura 1."""
    r = Rectangle(width=w, height=h, stroke_color=colore, stroke_width=3)
    e = etichetta(testo, size=size).next_to(r.get_corner(UP + LEFT), DOWN + RIGHT, buff=0.15)
    return VGroup(r, e)


def pagina(testo: str, colore=TEXT) -> VGroup:
    r = RoundedRectangle(corner_radius=0.1, width=1.7, height=0.8, stroke_color=colore,
                         stroke_width=3, fill_color=SURFACE, fill_opacity=1)
    return VGroup(r, MathTex(testo, color=colore, font_size=40).move_to(r))


def casella(s: str, color=TEXT, size: float = 24) -> VGroup:
    """Casella del log: un record."""
    txt = rec(s, color=color, size=size)
    r = Rectangle(width=txt.width + 0.3, height=0.62, stroke_color=color, stroke_width=2.5,
                  fill_color=SURFACE, fill_opacity=1)
    return VGroup(r, txt.move_to(r))


def colora(c: VGroup, col):
    """Animazione che colora una casella del log: bordo e testo, non il fondo."""
    return _Colora(c, col)


def _Colora(c: VGroup, col):
    nuova = c.copy()
    nuova[0].set_stroke(color=col)
    nuova[1].set_color(col)
    return Transform(c, nuova)


def striscia(records: list[tuple[str, str]], size: float = 24) -> VGroup:
    """Caselle affiancate da sinistra a destra (record, colore)."""
    g = VGroup(*[casella(s, c, size) for s, c in records])
    g.arrange(RIGHT, buff=0.08)
    return g


def lucchetto(aperto: bool = False, colore=MUTED) -> VGroup:
    corpo = RoundedRectangle(corner_radius=0.08, width=0.7, height=0.55, stroke_color=colore,
                             stroke_width=4, fill_color=SURFACE, fill_opacity=1)
    arco = Circle(radius=0.24, stroke_color=colore, stroke_width=5).get_subcurve(0, 0.5)
    arco.next_to(corpo, UP, buff=-0.02)
    if aperto:
        arco.rotate(0.6, about_point=arco.get_corner(DOWN + RIGHT)).shift(UP * 0.1)
    return VGroup(corpo, arco)


def lampo_guasto(scene: TimedScene, durata: float = 0.5) -> None:
    """Lampo arancione del guasto: lo schermo si accende e si spegne."""
    flash = Rectangle(width=config.frame_width + 1, height=config.frame_height + 1,
                      stroke_width=0, fill_color=ORANGE, fill_opacity=0.55)
    scene.add(flash)
    scene.run(flash.animate.set_fill(opacity=0), run_time=durata)
    scene.remove(flash)


def figura1(con_log: bool = False) -> VGroup:
    """Le due memorie degli appunti. Parti: ram, disco (e, con il log, base di dati e log)."""
    ram = riquadro(12.6, 2.7, "Memoria temporanea (buffer, RAM): volatile").move_to(UP * 1.75)
    disco = riquadro(12.6, 2.9, "Memoria permanente (disco): persistente").move_to(DOWN * 1.8)
    g = VGroup(ram, disco)
    if con_log:
        bd = riquadro(4.4, 2.0, "Base di dati", colore=MUTED, size=22)
        bd.move_to(disco[0].get_center() + LEFT * 3.85 + DOWN * 0.22)
        lg = riquadro(7.6, 2.0, "Log", colore=MUTED, size=22)
        lg.move_to(disco[0].get_center() + RIGHT * 2.3 + DOWN * 0.22)
        g.add(bd, lg)
    return g


# ---------------------------------------------------------------- scene

class Sigla(SiglaAstrobit):
    """Sigla del canale: Manim renderizza solo le scene definite in questo file."""


class Apertura(TimedScene):
    """«Hello, mondo! Oggi parliamo di affidabilità nei database…» fino alla sigla."""

    def construct(self):
        m = marchio(font_size=40).to_edge(UP, buff=0.6)
        tit = Text("Affidabilità: UNDO e REDO", font_size=72, slant=ITALIC)
        sotto = etichetta("cosa succede ai dati quando salta la corrente", size=32)
        sotto.next_to(tit, DOWN, buff=0.45)
        self.run(FadeIn(m, shift=DOWN * 0.2), run_time=0.8)
        self.at(t("Apertura", "titolo", 1.0))
        self.run(Write(tit), run_time=1.4)
        self.at(t("Apertura", "sotto", 3.0))
        self.run(FadeIn(sotto, shift=UP * 0.15), run_time=0.8)
        self.at(t("Apertura", "fine", 6.0))


class Gancio(TimedScene):
    """Il bonifico interrotto: Conferma, guasto, salvadanai, «?», o tutto o niente."""

    def construct(self):
        s = "Gancio"
        bott = RoundedRectangle(corner_radius=0.25, width=3.6, height=1.0, stroke_color=ACCENT,
                                fill_color=ACCENT, fill_opacity=0.15)
        bt = VGroup(bott, Text("Conferma", font_size=40, color=ACCENT).move_to(bott))
        self.run(FadeIn(bt), run_time=0.6)
        self.at(t(s, "click", 2.5))
        self.run(bt.animate.scale(0.9), run_time=0.15)
        self.run(bt.animate.scale(1 / 0.9), run_time=0.15)
        self.at(t(s, "corrente", 4.0))
        lampo_guasto(self, 0.4)
        self.remove(bt)
        self.wait(0.4)
        self.t += 0.4

        a = salvadanaio("A", 500).move_to(LEFT * 4)
        b = salvadanaio("B", 200).move_to(RIGHT * 4)
        self.at(t(s, "riavvio", 6.0))
        self.run(FadeIn(a), FadeIn(b), run_time=0.6)
        da, verso = a[0].get_right() + RIGHT * 0.6, b[0].get_left() + LEFT * 0.6
        c = moneta().move_to(da)
        self.add(c)
        self.run(c.animate.move_to(UP * 0.9), Transform(a[3], nuovo_saldo(a, 400)), run_time=1.0)
        q = Text("?", font_size=120, color=ORANGE).move_to(DOWN * 0.3)
        self.run(FadeIn(q, scale=0.5), run_time=0.5)

        self.at(t(s, "risposta", 11.0))
        self.run(FadeOut(q), c.animate.move_to(da), Transform(a[3], nuovo_saldo(a, 500)), run_time=0.9)
        self.run(c.animate.move_to(verso), Transform(a[3], nuovo_saldo(a, 400)), run_time=1.1)
        self.run(FadeOut(c, shift=DOWN * 0.4), Transform(b[3], nuovo_saldo(b, 300)), run_time=0.5)
        motto = Text("o tutto, o niente", font_size=44, slant=ITALIC, color=ACCENT)
        motto.move_to(DOWN * 2.6)
        self.run(Write(motto), run_time=0.9)
        self.at(t(s, "fine", 16.0))


class Transazione(TimedScene):
    """Due operazioni, una transazione; commit o abort; ACID."""

    def construct(self):
        s = "Transazione"
        op1 = MathTex(r"A \leftarrow A - 100", font_size=56)
        op2 = MathTex(r"B \leftarrow B + 100", font_size=56)
        ops = VGroup(op1, op2).arrange(DOWN, buff=0.4)
        self.run(Write(op1), run_time=0.8)
        self.run(Write(op2), run_time=0.8)
        self.at(t(s, "transazione", 5.0))
        box = SurroundingRectangle(ops, buff=0.35, color=ACCENT, corner_radius=0.15)
        nome = MathTex("T", color=ACCENT, font_size=56).next_to(box, LEFT, buff=0.3)
        self.run(Create(box), FadeIn(nome), run_time=0.9)
        tn = etichetta("un'unica unità di lavoro: o tutto o niente", size=32, color=TEXT)
        tn.next_to(box, DOWN, buff=0.5)
        self.at(t(s, "tutto", 9.0))
        self.run(FadeIn(tn, shift=UP * 0.1), run_time=0.7)

        # due esiti
        self.at(t(s, "esiti", 14.0))
        tx = VGroup(box, ops, nome)
        self.run(FadeOut(tn), tx.animate.scale(0.7).to_edge(UP, buff=0.9), run_time=0.8)
        sx, dx = tx.copy(), tx.copy()
        self.add(sx, dx)
        self.remove(tx)
        self.run(sx.animate.move_to(LEFT * 3.6 + UP * 0.6), dx.animate.move_to(RIGHT * 3.6 + UP * 0.6),
                 run_time=0.8)
        self.at(t(s, "commit", 16.0))
        c = rec("C(T)", GREEN, 34).next_to(sx, DOWN, buff=0.4)
        self.run(sx[0].animate.set_color(GREEN), FadeIn(c), run_time=0.6)
        ok = etichetta("confermata", 34, GREEN).next_to(c, DOWN, buff=0.3)
        self.run(FadeIn(ok), run_time=0.5)
        self.at(t(s, "abort", 20.0))
        a = rec("A(T)", MUTED, 34).next_to(dx, DOWN, buff=0.4)
        self.run(dx[0].animate.set_color(MUTED), FadeIn(a), dx[1].animate.set_opacity(0.15),
                 run_time=0.8)
        no = etichetta("annullata", 34, MUTED).next_to(a, DOWN, buff=0.3)
        self.run(FadeIn(no), run_time=0.5)
        self.at(t(s, "runtime", 24.0))
        rt = etichetta("deciso durante l'esecuzione: dal programma o dal sistema", 26)
        rt.move_to(DOWN * 2.9)
        self.run(FadeIn(rt), run_time=0.6)

        # ACID
        self.at(t(s, "acid", 33.0))
        self.run(*[FadeOut(m) for m in (sx, dx, c, ok, a, no, rt)], run_time=0.6)
        lettere = VGroup(*[Text(x, font_size=110) for x in "ACID"]).arrange(RIGHT, buff=2.4)
        lettere.move_to(UP * 1.2)
        parole = VGroup(*[etichetta(p, 30, TEXT) for p in
                          ("Atomicità", "Consistenza", "Isolamento", "Durability")])
        for p, l in zip(parole, lettere):
            p.next_to(l, DOWN, buff=0.3)
        pers = etichetta("(persistenza)", 24).next_to(parole[3], DOWN, buff=0.12)
        self.run(Write(lettere), run_time=0.9)
        self.run(FadeIn(parole), FadeIn(pers), run_time=0.7)
        self.at(t(s, "fuori", 39.0))
        resp = VGroup(etichetta("controllo\ndei vincoli", 22).next_to(parole[1], DOWN, buff=0.4),
                      etichetta("gestore della\nconcorrenza", 22).next_to(parole[2], DOWN, buff=0.4))
        fuori = etichetta("fuori da questo video", 26).move_to(DOWN * 2.3)
        self.run(VGroup(lettere[1:3], parole[1:3]).animate.set_opacity(0.3), FadeIn(resp),
                 FadeIn(fuori), run_time=0.8)
        self.at(t(s, "ad", 45.0))
        tn = etichetta("tutto o niente", 26, ACCENT).next_to(parole[0], DOWN, buff=0.5)
        cr = etichetta("ciò che è confermato resta", 26, ACCENT).next_to(pers, DOWN, buff=0.35)
        self.run(lettere[0].animate.set_color(ACCENT), lettere[3].animate.set_color(ACCENT),
                 FadeOut(fuori), FadeIn(tn), FadeIn(cr), run_time=0.8)
        self.at(t(s, "gestore", 50.0))
        g = Text("gestore dell'affidabilità", font_size=40, slant=ITALIC).move_to(DOWN * 2.8)
        self.run(Write(g), run_time=0.9)
        self.at(t(s, "fine", 56.0))


class RamDisco(TimedScene):
    """Le due memorie, la pagina modificata in RAM, il guasto, disco avanti o indietro."""

    def construct(self):
        s = "RamDisco"
        f1 = figura1()
        self.run(Create(f1[0][0]), FadeIn(f1[0][1]), run_time=0.7)
        self.at(t(s, "disco", 2.0))
        self.run(Create(f1[1][0]), FadeIn(f1[1][1]), run_time=0.7)

        self.at(t(s, "pagine", 6.0))
        p_disco = pagina("A=500").move_to(f1[1][0].get_center() + DOWN * 0.25)
        self.run(FadeIn(p_disco), run_time=0.5)
        p_ram = p_disco.copy()
        self.run(p_ram.animate.move_to(f1[0][0].get_center() + DOWN * 0.25), run_time=0.9)
        self.at(t(s, "modifica", 9.0))
        nuova = pagina("A=400", ACCENT).move_to(p_ram)
        self.run(ReplacementTransform(p_ram, nuova), run_time=0.6)
        diff = etichetta("il dato nuovo esiste solo in RAM", 24, ACCENT)
        diff.next_to(nuova, RIGHT, buff=0.3)
        self.at(t(s, "solo", 12.0))
        self.run(FadeIn(diff), Flash(nuova, color=ACCENT), run_time=0.8)
        self.at(t(s, "scende", 15.0))
        permane = etichetta("sul disco i dati restano", 28, TEXT).next_to(p_disco, LEFT, buff=0.6)
        self.run(FadeIn(permane), run_time=0.6)

        # guasto: la RAM sparisce, resta solo il disco
        self.at(t(s, "guasto", 18.0))
        lampo_guasto(self, 0.4)
        self.run(FadeOut(f1[0]), FadeOut(nuova), FadeOut(diff), run_time=0.6)
        dischi = VGroup()
        for contenuto in ((pagina("A=400", ORANGE), pagina("B=200")),
                          (pagina("A=500"), pagina("B=200"))):
            d = riquadro(5.6, 2.2, "disco dopo il guasto", size=20)
            pg = VGroup(*contenuto).arrange(RIGHT, buff=0.3).move_to(d[0].get_center() + DOWN * 0.15)
            dischi.add(VGroup(d, pg))
        dischi.arrange(RIGHT, buff=0.8).move_to(UP * 0.4)
        log_c = rec("C(T) nel log", GREEN, 24).next_to(dischi[1][0][0], UP, buff=0.15)
        self.at(t(s, "avanti", 22.0))
        fa = Arrow(LEFT, RIGHT, color=ORANGE).next_to(dischi[0], DOWN, buff=0.3)
        ea = etichetta("avanti: metà bonifico non confermato,\nma già sul disco", 26, ORANGE)
        ea.next_to(fa, DOWN, buff=0.2)
        self.run(FadeOut(f1[1]), FadeOut(p_disco), FadeOut(permane), run_time=0.5)
        self.run(FadeIn(dischi[0]), GrowArrow(fa), FadeIn(ea), run_time=0.8)
        self.at(t(s, "indietro", 27.0))
        fi = Arrow(RIGHT, LEFT, color=GREEN).next_to(dischi[1], DOWN, buff=0.3)
        ei = etichetta("indietro: bonifico confermato,\nma rimasto in RAM", 26, GREEN)
        ei.next_to(fi, DOWN, buff=0.2)
        self.run(FadeIn(dischi[1]), FadeIn(log_c), GrowArrow(fi), FadeIn(ei), run_time=0.8)
        self.at(t(s, "fine", 32.0))


class Log(TimedScene):
    """Il log: record del bonifico, valori prima e dopo, stato fisico e stato logico."""

    def construct(self):
        s = "Log"
        f1 = figura1(con_log=True)
        ram, disco, bd, lg = f1
        f1.remove(ram)
        f1.move_to(UP * 0.3)
        self.add(disco)
        self.run(FadeIn(bd), FadeIn(lg), run_time=0.8)
        freccia = Arrow(lg[0].get_corner(DOWN + LEFT) + UP * 0.35 + RIGHT * 0.3,
                        lg[0].get_corner(DOWN + RIGHT) + UP * 0.35 + LEFT * 1.0,
                        color=MUTED, stroke_width=3, buff=0)
        tempo = etichetta("tempo", 20).next_to(freccia, RIGHT, buff=0.1)
        self.run(GrowArrow(freccia), FadeIn(tempo), run_time=0.7)

        recs = striscia([("B(T)", TEXT), ("U(T,A,500,400)", TEXT), ("U(T,B,200,300)", TEXT),
                         ("C(T)", GREEN)], size=20)
        recs.move_to(lg[0].get_center() + UP * 0.15)
        self.at(t(s, "unico", 14.0))
        uno = etichetta("un solo log: ogni evento in coda, in ordine", 24, ACCENT)
        uno.next_to(disco[0], DOWN, buff=0.15)
        self.run(FadeIn(uno), run_time=0.6)
        for i, k in enumerate(("inizio", "modA", "modB", "commit")):
            self.at(t(s, k, 6.0 + 1.2 * i))
            self.run(FadeIn(recs[i], shift=LEFT * 0.3), run_time=0.45)

        # valori prima e dopo
        self.at(t(s, "valori", 18.0))
        self.run(FadeOut(uno), f1.animate.shift(DOWN * 1.4), VGroup(recs, freccia, tempo).animate.shift(DOWN * 1.4),
                 run_time=0.5)
        zoom = VGroup(recs[1].copy(), recs[2].copy()).arrange(DOWN, buff=0.35).scale(1.9)
        zoom.move_to(UP * 2.2)
        self.run(ReplacementTransform(VGroup(recs[1], recs[2]).copy(), zoom), run_time=0.8)
        bs, as_ = VGroup(), VGroup()
        for c, (b, a) in zip(zoom, (("500", "400"), ("200", "300"))):
            txt = c[1].text
            ib, ia = txt.index(b), txt.index(a)
            bs.add(c[1][ib:ib + 3])
            as_.add(c[1][ia:ia + 3])
        self.run(bs.animate.set_color(VAL), as_.animate.set_color(VAL), run_time=0.6)
        eb = etichetta("BS: valore prima", 26, VAL).next_to(zoom, LEFT, buff=0.4)
        ea = etichetta("AS: valore dopo", 26, VAL).next_to(zoom, RIGHT, buff=0.4)
        self.run(FadeIn(eb), FadeIn(ea), run_time=0.6)

        # stato fisico e stato logico
        self.at(t(s, "fisico", 27.0))
        self.run(FadeOut(VGroup(zoom, eb, ea)), f1.animate.shift(UP * 1.4),
                 VGroup(recs, freccia, tempo).animate.shift(UP * 1.4), run_time=0.5)
        sf = etichetta("⇒ stato fisico SF:\ncom'è", 30, TEXT).next_to(disco[0], DOWN, buff=0.35)
        sf.set_x(bd.get_x())
        self.run(FadeIn(sf), run_time=0.6)
        self.at(t(s, "logico", 31.0))
        sl = etichetta("⇒ stato logico SL:\ncome dovrebbe essere", 30, TEXT)
        sl.next_to(disco[0], DOWN, buff=0.35).set_x(lg.get_x())
        self.run(FadeIn(sl), run_time=0.6)
        self.at(t(s, "permanente", 37.0))
        br = Brace(disco[0], UP, color=ACCENT, buff=0.15)
        bt = etichetta("disco: memoria permanente, sopravvive al guasto", 28, ACCENT)
        bt.next_to(br, UP, buff=0.15)
        self.run(FadeIn(br), FadeIn(bt), run_time=0.7)

        self.at(t(s, "avanti", 44.0))
        self.run(*[FadeOut(m) for m in (f1, recs, freccia, tempo, sf, sl, br, bt)], run_time=0.6)
        asse = VGroup()
        for i, (prima, dopo, testo, col) in enumerate((("SL", "SF", "SF avanti rispetto a SL", ORANGE),
                                                       ("SF", "SL", "SF indietro rispetto a SL", GREEN))):
            y = 1.2 - 2.4 * i
            ln = Arrow(LEFT * 4.5 + UP * y, RIGHT * 4.5 + UP * y, color=MUTED, buff=0)
            p1 = MathTex(prima, color=TEXT).next_to(ln.point_from_proportion(0.35), UP, buff=0.2)
            p2 = MathTex(dopo, color=col).next_to(ln.point_from_proportion(0.7), UP, buff=0.2)
            d1 = Circle(radius=0.08, fill_opacity=1, color=TEXT).move_to(ln.point_from_proportion(0.35))
            d2 = Circle(radius=0.08, fill_opacity=1, color=col).move_to(ln.point_from_proportion(0.7))
            tx = etichetta(testo, 26, col).next_to(ln, DOWN, buff=0.25)
            asse.add(VGroup(ln, p1, p2, d1, d2, tx))
        self.run(FadeIn(asse[0]), run_time=0.7)
        self.at(t(s, "indietro", 47.0))
        self.run(FadeIn(asse[1]), run_time=0.7)
        self.at(t(s, "fine", 52.0))


class Aggiornamenti(TimedScene):
    """Quando avanzano SL (commit) e SF (scritture e checkpoint); la regola WAL."""

    def construct(self):
        s = "Aggiornamenti"
        f1 = figura1(con_log=True)
        ram, disco, bd, lg = f1
        self.add(f1)
        buf_log = riquadro(4.6, 1.6, "buffer del log", colore=MUTED, size=20)
        buf_log.move_to(ram[0].get_center() + RIGHT * 3.6 + DOWN * 0.3)
        pa = pagina("A=400", ACCENT).move_to(ram[0].get_center() + LEFT * 4.2 + DOWN * 0.3)
        pb = pagina("B=300", ACCENT).next_to(pa, RIGHT, buff=0.3)
        recs = striscia([("B(T)", TEXT), ("U(T,A,..)", TEXT), ("U(T,B,..)", TEXT)], size=18)
        recs.move_to(buf_log[0].get_center() + DOWN * 0.15)
        self.run(FadeIn(buf_log), FadeIn(pa), FadeIn(pb), FadeIn(recs), run_time=0.8)

        self.at(t(s, "commit", 3.0))
        c = casella("C(T)", GREEN, 18).next_to(recs, RIGHT, buff=0.08)
        self.run(FadeIn(c, shift=LEFT * 0.2), run_time=0.4)
        tutti = VGroup(recs, c)
        self.run(tutti.animate.move_to(lg[0].get_center() + UP * 0.1), run_time=0.9)
        forz = etichetta("forzata a C(T), A(T)", 22, GREEN).next_to(tutti, DOWN, buff=0.25)
        sl = etichetta("SL avanza", 34, GREEN).to_edge(UP, buff=0.15).shift(RIGHT * 3)
        self.run(FadeIn(forz), FadeIn(sl), Flash(c, color=GREEN), run_time=0.7)
        self.at(t(s, "ram", 9.0))
        self.run(Flash(pa, color=ACCENT), Flash(pb, color=ACCENT), run_time=0.8)

        # scrittura delle pagine e checkpoint
        self.at(t(s, "fisico", 14.0))
        pa2, pb2 = pa.copy(), pb.copy()
        self.run(pa2.animate.move_to(bd[0].get_center() + LEFT * 0.95 + DOWN * 0.1),
                 pb2.animate.move_to(bd[0].get_center() + RIGHT * 0.95 + DOWN * 0.1), run_time=1.0)
        qd = etichetta("quando serve spazio nel buffer, e sempre al CK", 22).next_to(disco[0], DOWN, buff=0.12)
        qd.align_to(disco[0], LEFT)
        self.run(FadeIn(qd), run_time=0.5)
        self.at(t(s, "checkpoint", 19.0))
        ck = casella("CK", CK, 18).next_to(tutti, RIGHT, buff=0.08)
        self.run(FadeIn(ck, shift=LEFT * 0.2), run_time=0.5)
        sf = etichetta("SF avanza", 34, ACCENT).to_edge(UP, buff=0.15).shift(LEFT * 3)
        self.run(FadeIn(sf), run_time=0.5)
        self.at(t(s, "periodico", 23.0))
        per = etichetta("periodico: ogni pochi minuti, anche senza commit", 24, MUTED)
        per.next_to(qd, DOWN, buff=0.12).align_to(qd, LEFT)
        self.run(FadeIn(per), run_time=0.6)

        # WAL
        self.at(t(s, "wal", 33.0))
        self.run(*[FadeOut(m) for m in (pa2, pb2, qd, per, sl, sf, forz, tutti, ck)], run_time=0.6)
        bs = casella("U(T,A,500,400)", VAL, 22).move_to(buf_log[0].get_center() + DOWN * 0.15)
        pa3 = pagina("A=400", ACCENT).move_to(pa)
        self.run(FadeOut(pb), FadeIn(bs), ReplacementTransform(pa, pa3), run_time=0.6)
        uno = Text("1", font_size=40, color=VAL).next_to(bs, LEFT, buff=0.3)
        self.run(FadeIn(uno), run_time=0.3)
        self.run(VGroup(uno, bs).animate.shift(lg[0].get_center() - bs.get_center()), run_time=1.0)
        due = Text("2", font_size=40, color=ACCENT).next_to(pa3, LEFT, buff=0.3)
        self.run(FadeIn(due), run_time=0.3)
        self.run(VGroup(due, pa3).animate.shift(bd[0].get_center() - pa3.get_center()), run_time=1.0)
        wal = Text("WAL: prima il log, poi la pagina", font_size=36, slant=ITALIC, color=VAL)
        wal.to_edge(UP, buff=0.12)
        self.run(Write(wal), run_time=0.8)

        # tabella SL contro SF
        self.at(t(s, "tabella", 42.0))
        self.run(*[FadeOut(m) for m in (f1, buf_log, bs, pa3, uno, due, wal)], run_time=0.6)
        righe = [("", "stato logico SL", "stato fisico SF"),
                 ("avanza", "al commit", "scritture delle pagine e CK"),
                 ("si legge", "nel log", "nella base di dati")]
        cx = (-5.0, -1.4, 3.3)
        tab = VGroup()
        for i, r in enumerate(righe):
            for j, c in enumerate(r):
                col = MUTED if j == 0 else (GREEN if j == 1 else ACCENT)
                tx = Text(c, font_size=34 if i == 0 else 30, color=col)
                tab.add(tx.move_to(np.array([cx[j], 1.3 - 1.2 * i, 0])))
        linee = VGroup(Line(LEFT * 6, RIGHT * 6, color=BORDER).move_to(UP * 0.7),
                       Line(LEFT * 6, RIGHT * 6, color=BORDER).move_to(DOWN * 0.5))
        self.run(FadeIn(tab), Create(linee), run_time=0.9)
        self.at(t(s, "fine", 50.0))


class NelTempo(TimedScene):
    """Figura 2 con i valori del bonifico, poi le tre zone del guasto e la figura 3."""

    def construct(self):
        s = "NelTempo"
        corsie = VGroup()
        nomi = ("Log su disco", "Buffer", "BD su disco")
        for i, n in enumerate(nomi):
            y = 2.0 - 1.9 * i
            ln = Line(LEFT * 4.8 + UP * y, RIGHT * 6.6 + UP * y, color=BORDER, stroke_width=3)
            corsie.add(VGroup(ln, etichetta(n, 22).next_to(ln, LEFT, buff=0.2)))
        self.run(FadeIn(corsie), run_time=0.7)

        xs = [-4.3, -2.6, -0.8, 1.1, 2.9, 4.8]
        voci = [("B(T)", TEXT), ("U(T,A,500,400)", TEXT), ("CK", CK), ("U(T,B,200,300)", TEXT),
                ("C(T)", GREEN), ("CK", CK)]
        log = VGroup(*[rec(v, c, 18).move_to(np.array([x, 2.3, 0])) for (v, c), x in zip(voci, xs)])
        y_buf, y_bd = 0.1, -1.8
        sf0 = MathTex(r"SF_0:\ A=500,\ B=200", font_size=30, color=MUTED).move_to(np.array([-3.6, y_bd - 0.45, 0]))
        self.run(FadeIn(sf0), run_time=0.5)

        def ck_giu(x, testo):
            d = DashedLine(np.array([x, 2.0, 0]), np.array([x, y_bd, 0]), color=CK)
            v = MathTex(testo, font_size=30, color=ACCENT).move_to(np.array([x + 0.5, y_bd - 0.45, 0]))
            return d, v

        self.at(t(s, "A", 3.0))
        ba = MathTex(r"A \leftarrow 400", font_size=32, color=ACCENT).move_to(np.array([xs[1], y_buf + 0.3, 0]))
        self.run(FadeIn(log[0]), FadeIn(log[1]), FadeIn(ba), run_time=0.7)
        self.at(t(s, "ck1", 5.0))
        d1, v1 = ck_giu(xs[2], r"SF_1:\ A=400")
        self.run(FadeIn(log[2]), Create(d1), FadeIn(v1), run_time=0.8)
        self.at(t(s, "B", 9.0))
        bb = MathTex(r"B \leftarrow 300", font_size=32, color=ACCENT).move_to(np.array([xs[3], y_buf + 0.3, 0]))
        self.run(FadeIn(log[3]), FadeIn(bb), run_time=0.6)
        self.at(t(s, "commit", 11.0))
        self.run(FadeIn(log[4]), Flash(log[4], color=GREEN), run_time=0.6)
        sl = Brace(VGroup(log[0], log[4]), UP, color=GREEN, buff=0.1)
        slt = MathTex("SL_1", font_size=30, color=GREEN).next_to(sl, UP, buff=0.05)
        self.run(FadeIn(sl), FadeIn(slt), run_time=0.5)
        self.at(t(s, "ck2", 15.0))
        d2, v2 = ck_giu(xs[5], r"SF_2:\ A=400,\ B=300")
        v2.shift(LEFT * 0.9)
        self.run(FadeIn(log[5]), Create(d2), FadeIn(v2), run_time=0.8)

        # dove cade il guasto
        self.at(t(s, "guasto", 21.0))
        x0, xc, xk = -4.8, xs[4], xs[5]
        zone = VGroup(
            Rectangle(width=xc - x0, height=4.9, stroke_width=0, fill_color=UNDO, fill_opacity=0.12)
            .move_to(np.array([(x0 + xc) / 2, 0.15, 0])),
            Rectangle(width=xk - xc, height=4.9, stroke_width=0, fill_color=REDO, fill_opacity=0.14)
            .move_to(np.array([(xc + xk) / 2, 0.15, 0])),
            Rectangle(width=6.6 - xk, height=4.9, stroke_width=0, fill_color=MUTED, fill_opacity=0.08)
            .move_to(np.array([(xk + 6.6) / 2, 0.15, 0])))
        testi = VGroup(etichetta("senza commit ⇒ da disfare", 22, UNDO).move_to(np.array([-1.5, -3.1, 0])),
                       etichetta("da rifare", 22, REDO).move_to(np.array([(xc + xk) / 2, -3.1, 0])),
                       etichetta("niente", 22).move_to(np.array([(xk + 6.6) / 2, -3.1, 0])))
        cursore = DashedLine(np.array([x0, 2.7, 0]), np.array([x0, -2.6, 0]), color=TEXT)
        self.add(cursore)
        self.run(cursore.animate.set_x(-1.5), FadeIn(zone[0]), run_time=1.0)
        self.run(FadeIn(testi[0]), run_time=0.5)
        self.at(t(s, "rifare", 26.0))
        self.run(cursore.animate.set_x((xc + xk) / 2), FadeIn(zone[1]), run_time=0.8)
        self.run(FadeIn(testi[1]), run_time=0.4)
        self.at(t(s, "allineato", 31.0))
        self.run(cursore.animate.set_x((xk + 6.6) / 2), FadeIn(zone[2]), FadeIn(testi[2]), run_time=0.8)

        self.at(t(s, "fine", 44.0))


class Riavvio(TimedScene):
    """La procedura di ripresa rifare-disfare (UNDO/REDO) in quattro passi."""

    def construct(self):
        s = "Riavvio"
        fasi = VGroup(etichetta("funzionamento normale", 28, TEXT), etichetta("guasto", 28, ORANGE),
                      etichetta("riavvio", 28, ACCENT)).arrange(RIGHT, buff=1.4).move_to(UP * 2.6)
        self.run(FadeIn(fasi), run_time=0.8)
        bd = riquadro(3.2, 1.6, "Base di dati", colore=MUTED, size=22).move_to(DOWN * 0.4)
        lk = lucchetto().next_to(bd[0], RIGHT, buff=0.3)
        chiusa = etichetta("chiusa agli utenti", 24).next_to(bd[0], DOWN, buff=0.25)
        self.at(t(s, "chiusa", 3.0))
        self.run(FadeIn(bd), FadeIn(lk), FadeIn(chiusa), run_time=0.7)
        self.at(t(s, "procedura", 7.0))
        tit = Text("Procedura di ripresa: UNDO/REDO", font_size=46, slant=ITALIC).move_to(UP * 1.4)
        self.run(Write(tit), run_time=1.0)

        # quattro passi
        self.at(t(s, "passi", 12.0))
        self.run(FadeOut(VGroup(fasi, bd, chiusa)), tit.animate.scale(0.75).to_edge(UP, buff=0.3),
                 lk.animate.to_corner(UP + RIGHT, buff=0.4), run_time=0.7)
        passi = VGroup(
            etichetta("1. trova l'ultimo CK", 30, TEXT),
            VGroup(etichetta("2. insiemi:", 30, TEXT), etichetta("UNDO", 30, UNDO), etichetta("e", 30, TEXT),
                   etichetta("REDO", 30, REDO)).arrange(RIGHT, buff=0.2),
            etichetta("3. all'indietro: disfa le UNDO, oggetto ← BS", 30, UNDO),
            etichetta("4. in avanti dal CK: rifà le REDO, oggetto ← AS", 30, REDO),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(UP * 0.6 + LEFT * 2.2)
        log = striscia([("B(T1)", TEXT), ("U(T1,..)", TEXT), ("B(T2)", TEXT), ("CK", CK),
                        ("C(T1)", GREEN), ("U(T2,..)", TEXT), ("B(T3)", TEXT), ("C(T3)", GREEN)],
                       size=20).move_to(DOWN * 2.6)
        self.run(FadeIn(log), run_time=0.6)
        self.run(FadeIn(passi[0]), Flash(log[3], color=ACCENT), colora(log[3], ACCENT), run_time=0.7)
        self.at(t(s, "insiemi", 15.0))
        self.run(FadeIn(passi[1]), run_time=0.6)
        regola = etichetta("REDO: commit dopo il CK · UNDO: né commit né abort", 24, MUTED)
        regola.next_to(passi, DOWN, buff=0.35).align_to(passi, LEFT)
        self.run(FadeIn(regola), run_time=0.5)
        colori = {"T1": REDO, "T3": REDO, "T2": UNDO}
        self.run(*[colora(log[i], colori[k]) for i, k in
                   ((0, "T1"), (1, "T1"), (2, "T2"), (4, "T1"), (5, "T2"), (6, "T3"), (7, "T3"))],
                 run_time=0.7)
        self.at(t(s, "indietro", 22.0))
        cur = Arrow(RIGHT * 0.6, LEFT * 0.6, color=UNDO, buff=0).next_to(log, DOWN, buff=0.12).align_to(log, RIGHT)
        self.run(FadeIn(passi[2]), FadeIn(cur), run_time=0.5)
        self.run(cur.animate.align_to(log, LEFT), run_time=1.3)
        self.at(t(s, "avanti", 28.0))
        cur2 = Arrow(LEFT * 0.6, RIGHT * 0.6, color=REDO, buff=0).next_to(log, DOWN, buff=0.12)
        cur2.set_x(log[3].get_x())
        self.run(FadeIn(passi[3]), FadeOut(cur), FadeIn(cur2), run_time=0.5)
        self.run(cur2.animate.align_to(log, RIGHT), run_time=1.1)

        # il bonifico
        self.at(t(s, "bonifico", 35.0))
        self.run(*[FadeOut(m) for m in (passi, regola, log, cur2, tit)], run_time=0.6)
        sx = VGroup(salvadanaio("A", 400), salvadanaio("B", 300)).arrange(RIGHT, buff=0.6).scale(0.75)
        dx = VGroup(salvadanaio("A", 500), salvadanaio("B", 200)).arrange(RIGHT, buff=0.6).scale(0.75)
        sx.move_to(LEFT * 3.5 + DOWN * 0.6)
        dx.move_to(RIGHT * 3.5 + DOWN * 0.6)
        tsx = VGroup(rec("C(T) nel log", GREEN, 28), etichetta("REDO, se serve", 26, REDO)).arrange(DOWN)
        tdx = VGroup(rec("C(T) assente", UNDO, 28), etichetta("UNDO", 26, UNDO)).arrange(DOWN)
        tsx.next_to(sx, UP, buff=0.5)
        tdx.next_to(dx, UP, buff=0.5)
        sep = Line(UP * 2.8, DOWN * 3, color=BORDER)
        self.run(FadeIn(sep), FadeIn(tsx), FadeIn(sx), run_time=0.8)
        self.at(t(s, "senza", 40.0))
        self.run(FadeIn(tdx), FadeIn(dx), run_time=0.8)
        self.at(t(s, "spariscono", 44.0))
        mai = etichetta("i soldi non spariscono mai", 32, ACCENT).to_edge(DOWN, buff=0.4)
        self.run(FadeIn(mai), run_time=0.6)

        # tante transazioni
        self.at(t(s, "tante", 48.0))
        self.run(*[FadeOut(m) for m in (sx, dx, tsx, tdx, sep, mai)], run_time=0.6)
        voci = [("T1", REDO), ("T2", UNDO), ("T1", REDO), ("T4", UNDO), ("T3", REDO), ("T2", UNDO),
                ("T3", REDO), ("T4", UNDO), ("T1", REDO)]
        lunga = striscia([(f"U({k},..)", MUTED) for k, _ in voci], size=20).move_to(UP * 0.3)
        self.run(FadeIn(lunga), run_time=0.6)
        self.run(*[colora(c, col) for c, (_, col) in zip(lunga, voci)], run_time=0.9)
        per = etichetta("transazione per transazione", 30, TEXT).next_to(lunga, DOWN, buff=0.6)
        self.run(FadeIn(per), run_time=0.5)
        self.at(t(s, "riaperta", 54.0))
        aperto = lucchetto(aperto=True, colore=GREEN).move_to(lk)
        self.run(ReplacementTransform(lk, aperto), run_time=0.6)
        self.at(t(s, "fine", 58.0))


class Chiusura(TimedScene):
    """Riepilogo, prossimo video, invito ad iscriversi, saluto."""

    def construct(self):
        s = "Chiusura"
        box = RoundedRectangle(corner_radius=0.2, width=12, height=2.6, stroke_color=ACCENT)
        cap = Text("In una frase", font_size=30, slant=ITALIC, color=ACCENT)
        cap.next_to(box.get_top(), DOWN, buff=0.2)
        frase = VGroup(
            etichetta("il commit fa avanzare lo stato logico,", 32, TEXT),
            etichetta("le scritture delle pagine e il checkpoint quello fisico,", 32, TEXT),
            etichetta("e al riavvio UNDO/REDO riallinea il disco al log.", 32, TEXT),
        ).arrange(DOWN, buff=0.15).next_to(cap, DOWN, buff=0.25)
        self.run(Create(box), FadeIn(cap), run_time=0.7)
        for i, k in enumerate(("logico", "fisico", "riavvio")):
            self.at(t(s, k, 1.0 + 2.5 * i))
            self.run(FadeIn(frase[i]), run_time=0.6)

        self.at(t(s, "prossimo", 10.0))
        self.run(VGroup(box, cap, frase).animate.scale(0.7).to_edge(UP, buff=0.4), run_time=0.7)
        pr = RoundedRectangle(corner_radius=0.15, width=7.4, height=2.2, stroke_color=MUTED)
        pt = VGroup(etichetta("prossimo video", 24),
                    Text("Esercizio sul log, passo per passo", font_size=34, slant=ITALIC)).arrange(DOWN)
        prossimo = VGroup(pr, pt.move_to(pr)).move_to(DOWN * 1.4)
        self.run(FadeIn(prossimo, shift=UP * 0.2), run_time=0.7)

        self.at(t(s, "iscriviti", 15.0))
        self.run(FadeOut(VGroup(box, cap, frase)), prossimo.animate.scale(0.6).to_corner(DOWN + RIGHT),
                 run_time=0.6)
        m = marchio(font_size=72).move_to(UP * 1.2)
        isc = RoundedRectangle(corner_radius=0.3, width=3.4, height=0.9, stroke_color=ACCENT,
                               fill_color=ACCENT, fill_opacity=0.2)
        isc = VGroup(isc, Text("Iscriviti", font_size=36).move_to(isc))
        like = RoundedRectangle(corner_radius=0.3, width=3.4, height=0.9, stroke_color=MUTED)
        like = VGroup(like, Text("Mi piace", font_size=36).move_to(like))
        bottoni = VGroup(isc, like).arrange(RIGHT, buff=0.8).move_to(DOWN * 0.8)
        self.run(FadeIn(m), run_time=0.7)
        self.run(FadeIn(isc, shift=UP * 0.2), run_time=0.5)
        self.at(t(s, "like", 19.0))
        self.run(FadeIn(like, shift=UP * 0.2), run_time=0.5)
        self.at(t(s, "grazie", 22.0))
        self.run(FadeOut(bottoni), m.animate.move_to(UP * 0.3), run_time=0.7)
        self.at(t(s, "fine", 27.0))
