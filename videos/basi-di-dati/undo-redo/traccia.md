# Affidabilità: UNDO e REDO — traccia

> **Registrazione.** Puoi registrare a pezzi, un file per capitolo. Per eliminare una frase (di servizio o sbagliata): 3 secondi di silenzio, la frase, poi «stop, taglia», pausa e riprendi.

Video di circa 7 minuti e mezzo, sigla compresa (timecode a circa 160 parole al minuto), solo voce (`presenter: false`). Il testo normale è il parlato: è scritto per essere detto, ma puoi riformularlo. Le righe **ANIM** descrivono cosa si vede a schermo e non vanno lette: ogni battuta ha la sua animazione. Le frasi in corsivo sono le transizioni.

Colori: REDO verde, UNDO arancione, BS/AS e formule lilla, checkpoint e assi grigi, guasto come linea tratteggiata chiara. Gli schemi (figure 1–3 e tabelle) sono quelli degli appunti.

Fuori da questo video: l'esercizio completo sul log (figura 4), rimandato al video successivo.

## 00:00 · Apertura

Hello, mondo! Oggi parliamo di affidabilità nei database: cosa succede ai dati quando salta la corrente.

> **ANIM:** su sfondo Astrobit compare il nome “Astrobit” in piccolo in alto, poi il titolo “Affidabilità: UNDO e REDO” in corsivo, con la riga lilla sotto.

## 00:05 · Sigla

> **ANIM:** sigla Astrobit, 5 secondi, uguale in tutti i video: il razzo attraversa l'universo di formule e compare il nome del canale.

## 00:10 · Gancio: il bonifico interrotto

Stai spostando cento euro dal conto A al conto B. Premi “Conferma” e, in quell'istante, nel data center della banca salta la corrente.

> **ANIM:** schermo scuro, un pulsante “Conferma”. Click, lampo arancione, tutto si spegne per mezzo secondo.

Al riavvio, dove sono i cento euro? Ancora su A, già su B, o spariti?

> **ANIM:** due salvadanai, A (500) e B (200). Una moneta da 100 parte da A, che scende a 400, e si blocca a metà strada. B resta 200. Un “?” arancione tra i due.

La risposta giusta è una sola: o il bonifico è avvenuto tutto, o non è avvenuto per niente.

> **ANIM:** la moneta torna indietro e poi riparte, come due possibilità sovrapposte: o tutta su A, o tutta su B. Mai a metà.

## 00:30 · Transazione: due soli esiti

Per il database quel bonifico sono due operazioni: togliere cento euro da A e aggiungerli a B. Una *transazione* è proprio questo: una sequenza di operazioni di lettura e scrittura che il DBMS tratta come un'unica unità di lavoro. O vanno a buon fine tutte, o è come se nessuna fosse mai stata eseguita: o tutto o niente.

> **ANIM:** le due operazioni A ← A-100 e B ← B+100 compaiono in colonna; un riquadro le racchiude e prende l'etichetta T.

Una transazione può finire in due soli modi. Confermata, con il *commit*: i suoi effetti diventano definitivi. Oppure annullata, con l'*abort*: deve essere come se non fosse mai iniziata. L'abort si decide a runtime: lo chiede il programma, per esempio se il saldo non basta, o lo impone il sistema, per esempio per un vincolo violato.

> **ANIM:** il riquadro T si sdoppia in due esiti affiancati: a sinistra si chiude con `C(T)`, bordo verde, “confermata”; a destra con `A(T)`, bordo grigio, le operazioni si dissolvono, “annullata”.

Le proprietà di una transazione si riassumono nell'acronimo ACID: atomicità, consistenza, isolamento e *Durability*, cioè persistenza. La C e la I esulano da questo video, perché le garantiscono altre parti del DBMS: l'isolamento il gestore della concorrenza, la consistenza il controllo dei vincoli. Qui ci interessano l'atomicità, tutto o niente, e la persistenza, ciò che è confermato resta. A garantirle è il gestore dell'affidabilità.

> **ANIM:** l'acronimo ACID completo, con le quattro parole sotto le lettere: Atomicità, Consistenza, Isolamento, Durability (persistenza). C e I si attenuano in grigio con l'etichetta “fuori da questo video” e i loro responsabili in piccolo (C: controllo dei vincoli; I: gestore della concorrenza). A e D si accendono con “tutto o niente” e “ciò che è confermato resta”; sotto compare “gestore dell'affidabilità”.

## 01:40 · RAM e disco

Il DBMS lavora con due memorie. La RAM è volatile: con un guasto si perde. Il disco è permanente: sopravvive al guasto.

> **ANIM:** figura 1, solo cornici: in alto “Memoria temporanea (buffer, RAM) – volatile”, in basso “Memoria permanente (disco) – persistente”.

Le operazioni delle transazioni, come le due del bonifico, si eseguono in RAM. Il DBMS copia dal disco le pagine che gli servono, le modifica in RAM e le riscrive sul disco più tardi. Quindi, per un po', il dato nuovo esiste solo in RAM.

> **ANIM:** una pagina con A=500 sale dal disco nel buffer e diventa A=400; sul disco resta A=500, con le due copie affiancate e la differenza evidenziata. Poi, con un ritardo visibile, la pagina scende e anche il disco mostra A=400.

Se salta la corrente, la RAM sparisce e resta solo il disco. E il disco può non essere come dovrebbe, in due modi opposti. Può essere *avanti*: contiene già metà di un bonifico che nessuno ha confermato. Oppure può essere *indietro*: manca un bonifico confermato, perché era rimasto in RAM.

> **ANIM:** lampo di guasto, il riquadro RAM si dissolve. Il disco si sdoppia in due versioni affiancate: a sinistra A=400, B=200, freccia in avanti, “disco avanti: non confermato, ma sul disco”; a destra A=500, B=200 con accanto `C(T)`, freccia all'indietro, “disco indietro: confermato, ma non sul disco”.

*Per rimettere a posto il disco, il DBMS ha bisogno di un'informazione in più.*

## 02:30 · Il log: stato fisico e stato logico

Questa informazione è il *log*: un diario in cui il DBMS annota ogni evento, in coda, nell'ordine in cui accade. Ogni singolo evento ha la sua annotazione, che si chiama *record*: l'inizio di una transazione, ognuna delle sue modifiche, il commit o l'abort. Il nostro bonifico, per esempio, lascia quattro record: inizio, modifica di A, modifica di B, commit. Il log è uno solo per tutte le transazioni: i record stanno in fila, uno dopo l'altro, su un'unica linea del tempo.

> **ANIM:** il riquadro del disco si divide in “Base di dati” e “Log” (figura 1 completa). Il Log è una striscia orizzontale con una freccia del tempo, fatta di caselle: ogni casella è un record, e la striscia cresce da sinistra a destra. Mentre la voce elenca i quattro record del bonifico, le caselle compaiono una alla volta: `B(T)` (inizio), `U(T,A,500,400)` (modifica di A), `U(T,B,200,300)` (modifica di B), `C(T)` (commit).

Per ogni modifica il record annota il valore prima e il valore dopo. Nel bonifico: A passa da 500 a 400, B da 200 a 300. A cosa servono tutti e due lo vediamo al riavvio.

> **ANIM:** zoom sulle due caselle `U`: i valori 500 e 200 si colorano di lilla con l'etichetta BS (valore prima), 400 e 300 con l'etichetta AS (valore dopo).

Sul disco ci sono quindi due cose. La base di dati, che è lo *stato fisico*: quello che c'è davvero. E il log, da cui si ricava lo *stato logico*: quello che dovrebbe esserci, cioè gli effetti di tutte e sole le transazioni confermate. Attenzione: tutti e due stanno sul disco, in memoria permanente. Per questo, dopo un guasto, il DBMS li ha ancora entrambi e può confrontarli. E le due situazioni di prima ora hanno un nome preciso: lo stato fisico è avanti rispetto allo stato logico, oppure è indietro.

> **ANIM:** sotto “Base di dati” compare “⇒ stato fisico SF: com'è”; sotto “Log” compare “⇒ stato logico SL: come dovrebbe essere”. Poi una graffa abbraccia entrambi, con l'etichetta “disco: memoria permanente, sopravvive al guasto”. Infine SF e SL si mettono su un asse, una volta con SF più avanti di SL e una volta più indietro, richiamando i due dischi della scena precedente.

## 03:45 · Quando si aggiornano i due stati

Lo stato logico avanza con il commit. Il commit infatti non scrive su disco la base di dati: scrive su disco il log, con tutti i record della transazione. Da quel momento la transazione è confermata, e lo stato logico è al sicuro in memoria permanente, anche se le pagine modificate sono ancora in RAM.

> **ANIM:** figura 1: i record del bonifico stanno prima nel buffer del log, in RAM. All'arrivo di `C(T)` scendono tutti insieme nel Log su disco, con l'etichetta “forzata a `C(T)`, `A(T)`”; le pagine con A=400 e B=300 restano nel buffer. In alto si accende “SL avanza”.

Lo stato fisico avanza quando il DBMS scrive le pagine sul disco: quando gli serve spazio e, di sicuro, a ogni *checkpoint*. Il checkpoint è un'operazione periodica, cioè eseguita a intervalli regolari, per esempio ogni pochi minuti, indipendentemente da quello che fanno le transazioni: copia sul disco tutte le pagine modificate, anche quelle di transazioni che non hanno ancora fatto il commit, e scrive nel log, sul disco, un record CK.

> **ANIM:** tutte le pagine del buffer scendono insieme nella Base di dati, con l'etichetta “quando serve al buffer, sempre al CK”; nel Log entra `CK` in grigio. In basso si accende “SF avanza”.

Una regola tiene in piedi tutto: prima di scrivere una pagina sul disco, il DBMS scrive nel log il valore vecchio. Si chiama *Write-Ahead Log*. Così, se sul disco finisce qualcosa di non confermato, il modo per disfarlo è già nel log. Riassumendo: lo stato logico avanza al commit e si legge nel log; lo stato fisico avanza quando le pagine scendono sul disco, e si legge nella base di dati.

> **ANIM:** frecce numerate: ① il record con il BS 500 scende nel Log; ② solo dopo la pagina con A=400 scende nella Base di dati. Etichetta “WAL”. In chiusura, la tabella SL contro SF degli appunti (lo scandiscono, quando, dove si legge).

## 05:00 · Il bonifico nel tempo

Mettiamo il bonifico su una linea del tempo: in alto il log, in mezzo la RAM, in basso il disco. T porta A a 400. Arriva un checkpoint: A=400 scende sul disco, anche se il commit non c'è ancora. Poi T porta B a 300, ed ecco il commit: lo stato logico avanza. Ma B=300 è ancora solo in RAM. Al checkpoint successivo scende anche B, e i due stati coincidono.

> **ANIM:** figura 2 degli appunti con i valori del bonifico: tre corsie (Log su disco, Buffer, BD su disco) e un cursore del tempo. Nel log compaiono `B(T)`, `U(T,A,500,400)`, `CK`, `U(T,B,200,300)`, `C(T)`, `CK`; nel buffer A ← 400 e B ← 300. A ogni CK una freccia tratteggiata scende e il disco passa da SF₀ (A=500, B=200) a SF₁ (A=400) e a SF₂ (A=400, B=300). In alto le graffe SL₀ e SL₁ si chiudono su `C(T)`.

Ora spostiamo il guasto. Prima del commit, T non è confermata e va disfatta: se un checkpoint ha già portato A=400 sul disco, il disco è avanti rispetto al log. Tra il commit e il checkpoint, il disco è indietro: gli manca una modifica confermata, che va rifatta. Dopo il checkpoint è tutto allineato.

> **ANIM:** un cursore “guasto in” scorre lungo l'asse e colora tre zone: fino a `C(T)` arancione “T senza commit ⇒ da disfare (dopo il primo CK, A=400 è su disco)”, tra `C(T)` e il CK verde “da rifare (B=300 solo in RAM)”, dopo il CK grigio “niente da fare”. Poi la figura 3: riga (a) SF → SL → guasto con l'arco verde “rifare (AS)”, “SF è indietro”; riga (b) SL → SF → guasto con l'arco arancione “disfare (BS)”, “SF è avanti”.

## 05:45 · Il riavvio: la procedura UNDO/REDO

Ed eccoci al riavvio. Torna la corrente, il DBMS riparte, ma la base di dati resta chiusa agli utenti finché non è stata rimessa a posto. Lo fa con la procedura di ripresa, chiamata *rifare–disfare*, o algoritmo UNDO/REDO.

> **ANIM:** linea del tempo in tre fasi: “funzionamento normale”, lampo “guasto”, “riavvio”. Sulla Base di dati compare un lucchetto “chiusa agli utenti”; sopra, il titolo “Procedura di ripresa: UNDO/REDO”.

Primo, trova nel log l'ultimo checkpoint. Secondo, divide le transazioni in due insiemi: in REDO quelle con il commit dopo il checkpoint, in UNDO quelle senza commit né abort. Terzo, percorre il log all'indietro, anche oltre il checkpoint se serve, e disfa le transazioni in UNDO, rimettendo i valori prima. Quarto, percorre il log in avanti dal checkpoint e rifà quelle in REDO, rimettendo i valori dopo.

> **ANIM:** i quattro passi numerati si accendono uno alla volta: 1) ultimo CK; 2) insiemi UNDO (arancione) e REDO (verde); 3) cursore arancione all'indietro, oggetto ← BS; 4) cursore verde in avanti dal CK, oggetto ← AS. Accanto al passo 2, la tabella della partizione degli appunti (nel log, significato, insieme).

Il nostro bonifico: se nel log c'è il commit, è confermato; al più va rifatto, e i cento euro arrivano su B. Se il commit non c'è, va disfatto e A torna a 500. In nessun caso i soldi spariscono.

> **ANIM:** tornano i salvadanai, a schermo diviso: a sinistra “`C(T)` nel log”, freccia verde “REDO, se serve”, A=400, B=300; a destra “`C(T)` assente”, freccia arancione UNDO, A=500, B=200. Il “?” arancione sparisce.

Con tante transazioni il ragionamento è lo stesso, ma si fa transazione per transazione: nello stesso guasto il disco può essere avanti per una e indietro per un'altra. Solo alla fine la base di dati viene riaperta.

> **ANIM:** il log come un'unica striscia con record di più transazioni mescolati; ogni record si colora di verde o arancione secondo l'insieme della sua transazione. Il lucchetto sulla Base di dati si apre.

## 06:55 · Chiusura

In una frase: il commit fa avanzare lo stato logico, la scrittura delle pagine e il checkpoint quello fisico, e al riavvio la procedura UNDO/REDO riallinea il disco al log. Nel prossimo video facciamo un esercizio completo, passo per passo.

> **ANIM:** riquadro “In una frase” con la frase scritta; poi l'anteprima del prossimo video (esercizio sul log degli appunti, figura 4).

Se vuoi entrare a far parte dell'universo Astrobit, iscriviti al canale e, se il video ti è stato utile, lascia un like.

> **ANIM:** il razzo della sigla attraversa lo schermo; compaiono i pulsanti “Iscriviti” e “Mi piace” in stile Astrobit.

Ti ringrazio per aver seguito fino alla fine. Ci vediamo al prossimo video!

> **ANIM:** schermata finale: “Astrobit” in corsivo con la riga lilla, e il riquadro del prossimo video.
