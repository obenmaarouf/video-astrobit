"""Identità visiva Astrobit condivisa da animazioni e montaggio (solo costanti, niente Manim).

Uso dei colori semantici: BLUE, ORANGE e GREEN distinguono le entità che si confrontano
(transazioni, insiemi, casi); ORANGE segnala anche conflitti e anomalie, GREEN ciò che è corretto.
ACCENT (azzurro-lavanda) mette in risalto formule, valori e note; MUTED è il testo secondario;
BORDER le linee di struttura (assi, corsie, separatori).
"""

# Valori presi dall'app Astrobit (adellamaggiora/astrobit-app, index.html, :root e grafo)
BG = "#0e1117"        # sfondo blu-nero (--paper)
SURFACE = "#161b24"   # superfici rialzate (--surface)
TEXT = "#e7eaf0"      # testo principale (--ink)
MUTED = "#9aa4b5"     # testo secondario (--muted)
BORDER = "#2b3242"    # bordi e linee di struttura (--rule)
ACCENT = "#9db3ff"    # accento azzurro-lavanda (--accent)
BLUE = "#3987e5"      # --s1
ORANGE = "#d95926"    # --s2
GREEN = "#7fd1a6"     # --ok

# Grafo dell'app: colori dei tipi di atomo, fili accesi, punte di diffrazione delle stelle
DEFINIZIONE = "#e8a23a"
CONCETTO = "#d9409f"
TEORIA = "#4db3f7"
METODO = "#2fcf9e"
EDGE = "#4b566d"      # filo del grafo: rgba(150,170,214,.30) sullo sfondo, un po' più visibile
EDGE_HI = "#bfe0ff"   # filo acceso (--edge-hi)
SPIKE = "#d6e2ff"     # punte di diffrazione

# Logo: stella a quattro punte con orbita inclinata (icons/logo.svg dell'app)
STAR = DEFINIZIONE
ORBIT = "#8fd0f5"

# Latin Modern Roman (in Debian/Ubuntu: pacchetto fonts-lmodern). Per le scene kit/fonts.conf
# tiene solo l'ottica 10 e prende da Latin Modern Math i simboli che mancano (π, ⊆, ≠, ∈, ...).
FONT = "Latin Modern Roman"
