"""Manim track for the MSF lab recording."""

import json
from pathlib import Path

from manim import DOWN, LEFT, RIGHT, UP, Arrow, Circle, FadeIn, Line, RoundedRectangle, Scene, Text, VGroup, config

from ruttobit.kit.sigla import Sigla as SiglaAstrobit
from ruttobit.kit.theme import ACCENT, BLUE, GREEN, MUTED, ORANGE, SURFACE, TEXT

FOLDER = Path(__file__).parent
EXCERPTS = json.loads(FOLDER.joinpath("source_excerpts.json").read_text(encoding="utf-8"))
MONO = "Latin Modern Mono"
# Il master ffmpeg è a 30 fps.
config.frame_rate = 30


def chapter_boundaries():
    return json.loads(FOLDER.joinpath("chapter_boundaries.json").read_text(encoding="utf-8"))

# Un quadro per traccia, nello stesso ordine di drive_video.
CHAPTERS = (
    ("Minimum Spanning Forest in C", "intro"),
    ("Il problema della foresta minima", "graph"),
    ("Un albero ricoprente minimo", "mst"),
    ("Da un albero a una foresta", "forest"),
    ("Una foresta per un grafo disconnesso", "forest"),
    ("La struttura del grafo", "StrutturaGrafo"),
    ("I parametri del programma", "cli"),
    ("Le opzioni lette da getopt", "OpzioniCLI"),
    ("I due file di ingresso", "cli"),
    ("Dal file al grafo", "parse"),
    ("Una riga alla volta", "LetturaGrafo"),
    ("Riconoscere intestazione e archi", "LetturaGrafo"),
    ("Il grafo dopo il parsing", "graph"),
    ("Inserimento degli archi nella hash", "InserimentoHash"),
    ("Aggiornamento delle liste di adiacenza", "ListeAdiacenza"),
    ("Un arco, due riferimenti", "alias"),
    ("Inserire prima, ordinare dopo", "OrdinaVicini"),
    ("Merge sort su liste concatenate", "merge"),
    ("Merge sort su liste concatenate", "MergeSort"),
    ("Il grafo è pronto per Kruskal", "pipeline"),
    ("Un insieme per ogni nodo", "MakeSet"),
    ("Le due ottimizzazioni di Union-Find", "uf"),
    ("Compressione del cammino", "PathCompression"),
    ("Scelta della radice", "UnionByRank"),
    ("Rango e aggiornamento della radice", "UnionByRank"),
    ("Il minimo della componente", "minimum"),
    ("Kruskal nel codice", "Kruskal"),
    ("Ordinare gli archi per peso", "OrdinaArchi"),
    ("Kruskal, arco per arco", "kruskal"),
    ("Archi e componenti", "mst"),
    ("La proprietà del taglio", "cut"),
    ("L’arco leggero del taglio", "cut"),
    ("Dal grafo alla foresta minima", "summary"),
)

EDGES = ((1, 2, 17), (1, 3, 10), (2, 4, 2), (3, 5, 0), (4, 6, 3), (2, 5, 1), (5, 6, 20))
FOREST = {0, 1, 2, 3, 10}
CROSSING = {1, 17, 20}
POINTS = {1: (-3.5, 1.65, 0), 2: (0, 1.65, 0), 4: (3.5, 1.65, 0),
          3: (-3.5, -0.75, 0), 5: (0, -0.75, 0), 6: (3.5, -0.75, 0)}


def label(value, size=34, color=TEXT, **kwargs):
    return Text(value, font_size=size, color=color, **kwargs)


def panel_text(rows):
    return VGroup(*(label(value, 34, color) for value, color in rows)).arrange(
        DOWN, buff=0.46, aligned_edge=LEFT
    )


def code_panel(key):
    excerpt = EXCERPTS[key]
    source = label(f"{excerpt['file']}  ·  righe {excerpt['first']}–{excerpt['last']}",
                   25, MUTED, font=MONO)
    lines = VGroup()
    for number, line in enumerate(excerpt["text"].splitlines(), excerpt["first"]):
        color = ACCENT if number in excerpt["focus"] else TEXT
        lines.add(label(f"{number:3d}  {line}", 28, color, font=MONO, disable_ligatures=True))
    lines.arrange(DOWN, aligned_edge=LEFT, buff=0.105)
    if lines.width > 12.25:
        lines.scale_to_fit_width(12.25)
    if lines.height > 4.65:
        lines.scale_to_fit_height(4.65)
    return VGroup(source, lines).arrange(DOWN, aligned_edge=LEFT, buff=0.3)


def graph_panel(kind, considered=None):
    edges, weights, nodes = VGroup(), VGroup(), VGroup()
    for a, b, weight in EDGES:
        if kind == "forest" and weight in CROSSING:
            continue
        if kind == "cut":
            color = GREEN if weight == 1 else ORANGE if weight in CROSSING else MUTED
        elif kind in {"mst", "forest", "kruskal"}:
            seen = considered is None or weight <= considered
            color = GREEN if seen and weight in FOREST else ORANGE if seen and kind == "kruskal" else MUTED
        else:
            color = BLUE
        edge = Line(POINTS[a], POINTS[b], color=color, stroke_width=5 if color != MUTED else 2)
        edges.add(edge)
        weight_label = label(str(weight), 31, color)
        weight_label.move_to(edge.get_center() + (UP if a in {1, 2} and b in {2, 4} else DOWN) * 0.28)
        if a == 5 and b == 6:
            weight_label.shift(RIGHT * 0.44 + UP * 0.4)
        weights.add(weight_label)
    for vertex, point in POINTS.items():
        color = BLUE if vertex in {1, 3, 5} else ACCENT
        circle = Circle(radius=0.27, stroke_color=color, stroke_width=3,
                        fill_color=SURFACE, fill_opacity=1).move_to(point)
        nodes.add(circle, label(str(vertex), 25).move_to(point))
    caption = {
        "graph": "grafo.gr  ·  6 vertici, 7 archi",
        "mst": "5 archi selezionati  ·  peso totale 16",
        "forest": "Ogni componente ha il proprio albero ricoprente",
        "cut": "Tra gli archi che attraversano il taglio, il minimo pesa 1",
        "kruskal": (f"Peso {considered} · arco aggiunto" if considered in FOREST
                    else f"Peso {considered} · arco scartato: formerebbe un ciclo"),
    }[kind]
    graph = VGroup(edges, weights, nodes)
    return VGroup(graph, label(caption, 28, MUTED)).arrange(DOWN, buff=0.45)


def parent_panel(compressed):
    positions = [LEFT * 4.2, LEFT * 1.4, RIGHT * 1.4, RIGHT * 4.2]
    items = VGroup(*(
        VGroup(Circle(radius=0.33, stroke_color=ACCENT, fill_color=SURFACE,
                      fill_opacity=1), label(str(i), 28)).move_to(point)
        for i, point in zip((6, 4, 2, 1), positions)
    ))
    links = VGroup()
    if compressed:
        positions = [LEFT * 3 + DOWN, DOWN, RIGHT * 3 + DOWN, UP * 1.4]
        for item, point in zip(items, positions):
            item.move_to(point)
        for point in positions[:3]:
            links.add(Arrow(point, positions[3], color=GREEN, buff=0.39))
    else:
        for first, last in zip(positions, positions[1:]):
            links.add(Arrow(first, last, color=BLUE, buff=0.39))
    graph = VGroup(links, items)
    return VGroup(graph, label("Ogni nodo visitato punta alla radice" if compressed
                               else "find_set risale i puntatori padre", 31, MUTED)).arrange(DOWN, buff=0.6)


PANELS = {
    "intro": (("Algoritmi e strutture dati", ACCENT), ("Grafo, Union-Find e Kruskal", MUTED)),
    "cli": (("-t    numero di thread", TEXT), ("-H   dimensione della hash", TEXT),
            ("-M   numero di mutex", TEXT), ("file_grafo   file_archi", ACCENT)),
    "parse": (("getline legge la riga", TEXT), ("p sp 6 7     intestazione", ACCENT),
              ("a 1 2 17     arco e peso", BLUE)),
    "alias": (("archiHash       →  arco(u, v)", ACCENT),
              ("vicini[u]          →  lo stesso arco", TEXT),
              ("vicini[v]          →  lo stesso arco", TEXT),
              ("Il campo msf vive nell’arco condiviso", MUTED)),
    "merge": (("Trova il punto medio con due puntatori", TEXT),
               ("Spezza la lista e ordina le metà", TEXT), ("Fondi le due liste già ordinate", ACCENT)),
    "pipeline": (("File .gr  →  tabella hash + liste dei vicini", TEXT),
                 ("Merge sort per ordinare le liste dei vicini", BLUE),
                 ("Kruskal per calcolare la foresta minima", GREEN)),
    "uf": (("find_set  →  radice e compressione del cammino", BLUE),
           ("union_set  →  unione per rango", ACCENT)),
    "minimum": (("La radice conserva il minimo della componente", ACCENT),
                ("Una radice può avere un identificatore più grande del minimo", TEXT),
                ("I nodi non radice hanno min = -1", MUTED)),
    "summary": (("Parsing  →  grafo e liste di adiacenza", BLUE),
                ("Union-Find  →  componenti e radici", ACCENT),
                ("Kruskal  →  foresta ricoprente minima", GREEN)),
}


def linked_list(values, color):
    boxes = []
    for value in values:
        bounds = RoundedRectangle(width=0.9, height=0.66, corner_radius=0.1,
                                  stroke_color=color, fill_color=SURFACE, fill_opacity=1)
        boxes.append(VGroup(bounds, label(str(value), 29).move_to(bounds)))
    nodes = VGroup(*boxes).arrange(RIGHT, buff=0.46)
    links = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=0.04, color=color,
                           stroke_width=3, max_tip_length_to_length_ratio=0.34)
                     for a, b in zip(boxes, boxes[1:])))
    return VGroup(nodes, links)


def merge_panel():
    inputs = VGroup(linked_list((2, 6), BLUE), linked_list((1, 4), ACCENT)).arrange(RIGHT, buff=1.6)
    assembly = linked_list((1, 2, 4, 6), GREEN)
    return VGroup(label("Due sottoliste ordinate", 30, MUTED), inputs,
                  Arrow(UP * 0.4, DOWN * 0.4, color=MUTED, buff=0),
                  assembly, label("L’uscita riusa i nodi delle liste", 27, MUTED)).arrange(DOWN, buff=0.3)


def content_panel(key):
    if key in EXCERPTS:
        return code_panel(key)
    if key in PANELS:
        return panel_text(PANELS[key])
    if key == "merge_diagram":
        return merge_panel()
    return graph_panel(key)


def frame(title, body):
    heading = label(title, 44)
    group = VGroup(heading, body).arrange(DOWN, aligned_edge=LEFT, buff=0.48)
    if group.width > 12.8:
        group.scale_to_fit_width(12.8)
    if group.height > 6.7:
        group.scale_to_fit_height(6.7)
    return group


class Apertura(Scene):
    def construct(self):
        intro_end = chapter_boundaries()[1]
        title, key = CHAPTERS[0]
        self.add(frame(title, panel_text(PANELS[key])))
        self.wait(max(0.1, intro_end + 0.1), frozen_frame=True)


class Sigla(SiglaAstrobit):
    pass


class ProgettoMSF(Scene):
    def show(self, title, body, duration):
        if duration < 0.1:
            return
        group = frame(title, body)
        self.clear()
        if duration >= 2.5:
            self.play(FadeIn(group), run_time=0.2)
            duration -= 0.2
        else:
            self.add(group)
        self.wait(duration, frozen_frame=True)

    def construct(self):
        boundaries = chapter_boundaries()
        if len(boundaries) != len(CHAPTERS) + 1:
            raise ValueError(f"{len(boundaries) - 1} registrazioni per {len(CHAPTERS)} capitoli")
        # Arrotonda gli estremi ai frame, così il montaggio non accumula errori fra i capitoli.
        fps = float(self.camera.frame_rate)
        cues = json.loads(FOLDER.joinpath("cues.json").read_text(encoding="utf-8"))
        for index, (title, key) in enumerate(CHAPTERS[1:], 1):
            start = round((boundaries[index] - boundaries[1]) * fps)
            end = round((boundaries[index + 1] - boundaries[1]) * fps)
            duration = (end - start) / fps
            chapter_cues = cues.get(str(index + 1), [])
            internal = [(round((time - boundaries[1]) * fps), card) for time, card in chapter_cues
                        if boundaries[index] < time < boundaries[index + 1]]
            if internal:
                starts = [(start, key), *internal, (end, None)]
                for (first, card), (last, _) in zip(starts, starts[1:]):
                    card_title = EXCERPTS[card]["title"] if card in EXCERPTS else title
                    self.show(card_title, content_panel(card), (last - first) / fps)
            elif key == "kruskal":
                ordered = sorted(weight for _, _, weight in EDGES)
                for weight in ordered:
                    self.show(title, graph_panel(key, weight), duration / len(ordered))
            elif key == "PathCompression" and duration > 8:
                self.show(title, code_panel(key), duration * 0.57)
                self.show(title, parent_panel(False), duration * 0.18)
                self.show(title, parent_panel(True), duration * 0.25)
            else:
                self.show(title, content_panel(key), duration)
        # Una breve coda assorbe la quantizzazione dei frame. ffmpeg taglia al termine della voce.
        self.wait(0.5, frozen_frame=True)
