# ruttobit-video

Produzione dei video del canale ruttobit (informatica, studenti unipi): trascrizione, animazioni Manim e montaggio con ffmpeg, tutto in GitHub Actions.

## Flusso
1. Registra e monta il video come vuoi (oppure prepara solo l'audio), caricalo su Drive e condividilo con **Chiunque abbia il link** (Visualizzatore). Nessuna chiave né autorizzazione.
2. **Actions > Ingest video da Drive > Run workflow**, con il nome nella forma `corso/video` (es. `fondamenti-di-informatica/insiemi`) e il link. La CI scarica il video, lo trascrive con Whisper e committa `videos/corso/video/` con `video.yaml`, `scenes.py`, `transcript.txt`, `words.json`.
   **Registrazione a pezzi**: se registri un file per capitolo, incolla nel campo del link tutti i link, separati da spazi, nell'ordine in cui vanno nel video. La CI li unisce in un'unica traccia prima della trascrizione e li salva in `drive_video` come lista; `Produci video` li riscarica e li riunisce allo stesso modo. I pezzi devono essere tutti solo audio o tutti video (i video si adattano alla risoluzione del primo). Rilanciare l'ingest su un video esistente aggiorna `drive_video` e la trascrizione, senza toccare animazioni e segmenti.
3. Dalla trascrizione si compilano `animations` e `segments` in `video.yaml` e si scrivono le scene in `scenes.py` (blocchi riusabili in `src/ruttobit/kit/`).
4. **Actions > Produci video > Run workflow**, con il nome `corso/video` del solo video da produrre e la qualità (`h` finale, `l` anteprima veloce). La CI scarica di nuovo il video, renderizza le scene, monta e pubblica il file come artifact del run (30 giorni): Actions > il run > *Artifacts*. Il workflow parte **solo a mano**: i push su main (anche quelli dell'ingest) non fanno partire nulla e non consumano minuti.

Note: il repository deve restare **privato** (l'ID del video è in `video.yaml`); gli artifact li scarica solo chi ha accesso al repository. Drive può bloccare per qualche ora i file molto scaricati. Su un repository privato i minuti di Actions gratuiti sono limitati: `Produci video` è il passo più costoso.

## Frasi da tagliare: «stop, taglia»
Mentre registri puoi dire frasi di servizio («adesso parte l'animazione del log») o sbagliare e ripetere: basta chiuderle con **«stop, taglia»**. La pipeline toglie il marcatore e tutto quello che hai detto **dopo la tua ultima pausa** (almeno 3 secondi di silenzio).
- *Frase di servizio*: pausa di 3 secondi, «adesso parte l'animazione del log, stop, taglia», pausa, riprendi.
- *Errore*: «stop, taglia», pausa, ripeti la frase da capo. Il taglio parte dall'ultima pausa di 3 secondi: se vuoi togliere solo la frase sbagliata, fermati 3 secondi prima di ricominciarla.

Basta ricordarsi di stare zitto 3 secondi prima della frase da eliminare. Un marcatore torna indietro al massimo di 20 s: se non trova una pausa toglie solo «stop, taglia» e lo segnala. "Taglia" da solo (es. "la taglia dell'input") non taglia nulla; valgono anche "stop, taglio".

I tagli si trovano durante l'ingest, dalla trascrizione con i tempi delle parole, e finiscono in `cuts.yaml` (secondi sulla registrazione originale, con il testo eliminato). Si applicano **prima** di calcolare i tempi delle animazioni: `transcript.txt` e i trigger usano già la timeline senza tagli, e in `transcript.txt` ogni taglio compare come riga `✂ tagliati … s (…sull'originale): testo`. Se un taglio è sbagliato si corregge o si cancella a mano in `cuts.yaml` e si rilancia Produci video; `ruttobit prepare` senza `--force` lo conserva, un nuovo ingest lo ricalcola.

## Struttura fissa di ogni traccia
Ogni video del canale Astrobit segue lo stesso schema, dando del tu a chi guarda:
1. **Apertura**: «Hello, mondo! Oggi parliamo di ‹argomento›, ‹breve descrizione›.» La descrizione dice di cosa parla il video senza svelare la risposta al gancio.
2. **Sigla** (7 s, uguale in tutti i video): scena `Sigla` di `ruttobit.kit.sigla`; in `scenes.py` la si dichiara con `from ruttobit.kit.sigla import Sigla as SiglaAstrobit` e `class Sigla(SiglaAstrobit): pass` (Manim renderizza solo le scene definite nel file). Finisce sul marchio dell'app (logo + «Astrobit») con la stella che si accende come un nodo colpito nel grafo dell'app. Ha il suo audio, sintetizzato in `kit/sigla_audio.py` sugli stessi tempi (rombo del razzo con un piccolo carillon, swish all'uscita, silenzio, «plin» sul lampo della stella): il montaggio lo mescola alla voce. In `video.yaml` mettila con `pause: true` subito dopo il saluto: la voce si ferma per tutta la sigla e riprende dopo, quindi registri senza pause.
3. **Gancio**, poi il video.
4. **Riepilogo** e anteprima del prossimo video.
5. **Invito**: «Se vuoi entrare a far parte dell'universo Astrobit, iscriviti al canale e, se il video ti è stato utile, lascia un like.»
6. **Saluto**: «Ti ringrazio per aver seguito fino alla fine. Ci vediamo al prossimo video!»

In testa a ogni traccia va la nota per la registrazione: «Puoi registrare a pezzi, un file per capitolo. Per eliminare una frase (di servizio o sbagliata): 3 secondi di silenzio, la frase, poi «stop, taglia», pausa e riprendi.»

## `video.yaml`
Solo dati, nessuna logica: la CI lo legge e lo traduce in comandi Manim e ffmpeg.

| Campo | Significato |
|---|---|
| `title` | titolo |
| `source` | file scaricato da Drive (default `raw/source`, non versionato), video o solo audio; la sua traccia audio è la voce |
| `drive_video` | ID del file su Drive, oppure lista di ID (un capitolo ciascuno) uniti in quell'ordine |
| `presenter` | `true`: compari tu nel video (serve un file con traccia video); `false`: solo animazioni e figure. L'ingest lo imposta guardando il file (video = `true`, solo audio = `false`); puoi cambiarlo a mano |
| `animations` | lista di `scene` (in `scenes.py`) o `clip` (mp4), con inizio da `trigger` (parola del parlato, cercata in `words.json`; `occurrence` per la ripetizione) oppure `at` (secondi); `offset` per affinare. Se la clip ha una traccia audio (come la sigla), si sente al suo istante insieme alla voce. Con `pause: true` la voce si ferma per tutta l'animazione e riprende alla sua fine (es. la sigla dopo il saluto): `at` e `trigger` restano sui tempi del parlato e tutto ciò che viene dopo si sposta da solo |
| `segments` | intervalli (secondi) con `layout` |

Layout dei segmenti: `animation_only` (solo animazione), `presenter_full` (tu a schermo intero), `presenter_pip` (animazione con te in un riquadro), `split` (schermo diviso). Con `presenter: false` i layout con te ripiegano su `animation_only`. Senza `segments`: animazione con te nel riquadro, o solo animazione.

## Comandi locali (opzionali)
```bash
pip install -e '.[dev,transcribe]'     # servono ffmpeg, le librerie di Manim (cairo, pango) e fonts-lmodern
ruttobit fetch videos/corso/video           # scarica da Drive (e unisce i capitoli) in raw/source
ruttobit prepare videos/corso/video         # trascrive (--force per rifare)
ruttobit plan videos/corso/video            # istanti delle animazioni e avvisi sui segmenti
ruttobit build videos/corso/video           # render e montaggio in build/video/ (--quality l per l'anteprima)
manim -pql videos/corso/video/scenes.py NomeScena   # anteprima di una scena
```

## Struttura
- `src/ruttobit/`: codice (`kit/` = solo componenti Manim generici, validi per qualunque video: tema, tempi, sigla; il codice di un singolo video sta nel suo `scenes.py`)

## Stile grafico
Le animazioni usano l'identità dell'app Astrobit ([astrobit-app](https://github.com/adellamaggiora/astrobit-app)): carattere Latin Modern Roman (titoli in corsivo, con `title()`), sfondo `#0e1117`, testo `#e7eaf0`, testo secondario `#9aa4b5`, linee `#2b3242`, accento `#9db3ff`, e i colori semantici blu `#3987e5`, arancione `#d95926`, verde `#7fd1a6` per distinguere transazioni, insiemi o stati (arancione anche per conflitti e anomalie). Grafi e nodi usano i colori dei tipi di atomo dell'app (definizione `#e8a23a`, concetto `#d9409f`, teoria `#4db3f7`, metodo `#2fcf9e`). I valori stanno in `src/ruttobit/brand.py`; `kit/theme.py` li rende predefiniti in Manim (basta importare qualunque modulo di `ruttobit.kit`) e le scene prendono i colori da lì, non da quelli di Manim. Lo stesso sfondo riempie le parti libere del montaggio.

Logo, marchio e lampo della stella sono in `kit/logo.py` (`logo()`, `marchio()`, `lampo()`), presi da `icons/logo.svg` e dal grafo dell'app. L'icona del canale (800×800) si genera con `manim -qh -s --resolution 800,800 src/ruttobit/kit/icona.py Icona`.
- `videos/<corso>/<video>/`: `traccia.md` (facoltativa, scritta prima di registrare), `video.yaml`, `scenes.py` (le scene e gli aiuti specifici di quel video), `transcript.txt`, `words.json`, `cuts.yaml`. I nomi dei video devono essere unici tra i corsi: i file montati prendono il nome del video
- `.github/workflows/`: `ingest.yml` e `produce.yml`
- `tests/`

Stato: la pipeline di montaggio è provata con clip sintetiche; Manim, Whisper, il download da Drive e i workflow non sono ancora stati eseguiti su un video reale.
