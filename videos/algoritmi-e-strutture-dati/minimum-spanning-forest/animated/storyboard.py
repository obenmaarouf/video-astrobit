"""Visual cues matched to the Italian narration, on the pre-sigla audio timeline."""
from animate import AMBER, BLUE, BORDER, GREEN, MUTED, RED, TEXT, arrow, beat, box, connect, label, pointers, sequence


def graph(names, points, edges, selected=(), active=(), rejected=(), groups=None, display="weights"):
    result={}
    for i, (name,(x,y)) in enumerate(zip(names,points)):
        color = groups.get(name,BLUE) if groups else BLUE
        result[name]=box(x,y,name,color,w=65,h=65,kind="node")
    for a,b,w in edges:
        key=a+b
        color=GREEN if key in selected else RED if key in rejected else AMBER if key in active else MUTED
        connect(result,key,a,b,color,str(w) if display=="weights" else "",False)
    return result


PALACES = ("A","B","C","D")
QUAD = ((280,120),(280,445),(630,120),(630,445))
FIBER = (("A","B",5),("A","C",1),("C","B",2),("B","D",3),("C","D",6),("A","D",8))


def fiber():
    title="Collegare quattro palazzi al costo minimo"
    beat(40.0,title,"MST · Un albero di copertura per un grafo pesato, non orientato e connesso.",
         graph(PALACES,QUAD,FIBER))
    beat(51.9,title,"I pesi sugli archi rappresentano il costo dei collegamenti.",graph(PALACES,QUAD,FIBER))
    beat(63.7,title,"Il criterio è il costo totale dell’albero che collega tutti i vertici.",
         graph(PALACES,QUAD,FIBER,("AC","CB","BD")) | {"cost":label(455,548,"1 + 2 + 3 = 6",GREEN,35)})
    title="L’operatore di fibra ottica"
    beat(71.6,title,"Esempio illustrativo. Ogni nodo del grafo corrisponde a un palazzo.",
         graph(PALACES,QUAD,()))
    beat(82.0,title,"Ogni collegamento possibile ha un costo di installazione.",
         graph(PALACES,QUAD,FIBER))
    for t,chosen,total,txt in ((97.5,("AC",),1,"A → C"),(99.5,("AC","CB"),3,"C → B"),(101.6,("AC","CB","BD"),6,"B → D")):
        beat(t,title,f"{txt} · Il collegamento entra nell’albero. Costo parziale: {total}.",
             graph(PALACES,QUAD,FIBER,chosen)|{"cost":label(455,548,str(total),GREEN,41)})
    beat(106.8,title,"I tre archi selezionati collegano tutti i palazzi.",
         graph(PALACES,QUAD,[edge for edge in FIBER if edge[0]+edge[1] in {"AC","CB","BD"}],("AC","CB","BD")) |
         {"cost":label(455,548,"Costo totale   6",GREEN,38)})
    title="Una foresta per quartieri separati"
    names=tuple("ABCDEFGH")
    points=((96,130),(96,390),(338,130),(338,390),(560,130),(560,390),(805,130),(805,390))
    links=FIBER+(("G","E",1),("E","F",2),("F","H",3),("G","H",6),("E","H",8))
    groups={n:BLUE if n in "ABCD" else AMBER for n in names}
    def view(chosen):
        return graph(names,points,links,chosen,groups=groups)|{
            "border":arrow((452,60),(452,500),"#465267",directed=False),
            "q1":label(217,518,"Quartiere 1",BLUE), "q2":label(682,518,"Quartiere 2",AMBER)}
    beat(119.7,title,"MSF · Si cerca un MST per ogni componente connessa.",view(()))
    beat(138.2,title,"I due quartieri sono componenti indipendenti.",view(()))
    beat(167.8,title,"Quartiere 1 · A–C, C–B e B–D formano il primo albero.",view(("AC","CB","BD")))
    beat(181.1,title,"Quartiere 2 · G–E, E–F e F–H completano la foresta.",view(("AC","CB","BD","GE","EF","FH")))


def structures():
    title="Come il progetto rappresenta il grafo"
    base={"hash":box(230,110,"archiHash",BLUE,205),"vicini":box(230,245,"vicini",BLUE,205),
          "cCon":box(230,380,"cCon",BLUE,205),"sync":box(230,510,"sync",BLUE,205)}
    def topic(t,field,desc,lines,caption):
        view=dict(base)
        view[field]=(*view[field][:3],GREEN)
        view["value"]=box(660,view[field][1][1],desc,GREEN,360)
        connect(view,"link",field,"value",GREEN)
        beat(t,title,caption,view,"StrutturaGrafo",lines)
    topic(192,"hash","bucket → archi",(52,53),"La tabella hash contiene gli archi. Il concatenamento risolve le collisioni.")
    topic(204.6,"vicini","vicini[i] → lista",(54,),"L’indice i individua la lista dei vicini del nodo i, ordinata per identificatore.")
    topic(225.1,"cCon","cCon[i] = minimo",(55,),"Ogni componente sarà identificata dal suo minimo.")
    topic(244.4,"cCon","numCoCo · costoMSF",(51,56,57),"La struttura conserva anche contatori e costo della foresta.")
    topic(255.0,"sync","sincronizzazione",(58,),"sync raccoglie i costrutti usati nella parte concorrente.")
    title="Dal comando alle variabili"
    tokens=("./msf.out","-t","3","-H","100000","-M","1000","minimo.gr","empty")
    def cli_view(active=None,out=None):
        view={f"tok{i}":box(229+i%4*155,120+i//4*82,value,
                             GREEN if i==active else BLUE,136,54)
              for i,value in enumerate(tokens)}
        if active is not None:
            pointers(view,[("optind",f"tok{active}",AMBER)])
        if out:
            view["read"]=label(455,430,out,GREEN,28)
        return view
    beat(276.0,title,"La prima parte del comando indica l’eseguibile, le opzioni e i due file.",cli_view())
    beat(312.6,title,"I token occupano posizioni distinte in argv.",cli_view(),"OpzioniCLI",(145,))
    beat(397.4,title,"optind avanza lungo argv alla ricerca di un’opzione.",cli_view(1),"OpzioniCLI",(145,))
    beat(434.8,title,"Il carattere restituito è t. optarg punta al valore 3.",
         cli_view(2,"opt = 't'    optarg → \"3\""),"OpzioniCLI",(145,147,149))
    beat(441.5,title,"Lo stesso passaggio associa H e M ai loro argomenti.",
         cli_view(4,"'H' → 100000    'M' → 1000"),"OpzioniCLI",(151,153,157))
    beat(477.1,title,"Il ciclo termina quando getopt restituisce −1.",cli_view(7,"getopt → −1"),"OpzioniCLI",(145,))
    beat(501.3,title,"argc − optind controlla che restino esattamente i due nomi file.",
         cli_view(7,"argomenti rimanenti: 2"),"CLIControl",(160,165))


def input_parsing():
    title="getline · Dal file al buffer"
    def getline_state(step):
        old = r"a 1 2 17\n"
        long = r"c arco dal nodo 1 al nodo 2 di peso 17\n"
        value = long if step>=7 else old if step>=3 else ""
        n=(64 if step>=6 else 16) if step else 0
        addr = "0x2400" if step>=6 else "0x1000" if step else "NULL"
        o={"file":box(450,70,"file_grafo",BLUE,222),
           "row1":box(450,135,old,GREEN if step in {2,3} else MUTED,460,55),
           "row2":box(450,197,long,AMBER if step in {4,5,6} else GREEN if step>=7 else MUTED,690,55),
           "line":box(180,287,"line → "+addr,BLUE,290),
           "n":box(456,287,f"n = {n}",GREEN if step>=6 else BLUE,184),
           "len":box(713,287,f"len = {len(value.replace(chr(92)+'n',chr(10))) if value else '—'}",BLUE,209),
           "base":label(455,359,"Buffer di destinazione · celle da 1 byte",MUTED,24)}
        data=list(value[:-2])+[r"\n",r"\0"] if value else []
        if n:
            for i in range(n):
                yy=419+(i//22)*41
                xx=85+(i%22)*34
                o[f"byte{i}"]=box(xx,yy,data[i] if i<len(data) else "",GREEN if i<len(data) else BORDER,29,34)
            connect(o,"linebuf","line","byte0",BLUE)
        else:
            o["null"]=box(180,419,"NULL",MUTED,135)
            connect(o,"linebuf","line","null",BLUE)
        if step in {2,3,7}:
            o["copy"]=arrow((850,203),(850,392),GREEN)
        if step in {4,5}:
            o["warn"]=label(450,548,"La riga successiva supera la capacità.",AMBER,26)
        if step>=6:
            o["warn"]=label(450,548,"Capacità e indirizzi esemplificativi.",AMBER,25)
        return o
    for t,step,text,mark in [
        (537.6,0,"Il parsing parte dal file del grafo. line e n sono inizializzati nel tuo main.",(165,166,167)),
        (566.2,1,"getline riceve &line, &n e file_grafo. Il chiamante passa gli indirizzi aggiornabili.",(171,)),
        (584.0,1,"line tiene l’indirizzo del primo carattere. n tiene la capacità del buffer.",(166,167)),
        (594.8,2,"Il cursore sul file passa alla riga da leggere.",(171,)),
        (605.3,3,"La prima riga entra nel buffer. Il contenuto include la fine riga e il terminatore.",(171,)),
        (616.4,4,"La riga seguente è più lunga della capacità disponibile.",(171,)),
        (622.7,6,"Il buffer cresce tramite riallocazione. Le dimensioni qui sono esemplificative.",(171,)),
        (629.4,7,"La nuova riga entra nel buffer più grande. len conta la lettura, n la capacità.",(171,)),
        (634.9,8,"Al ritorno della chiamata, n contiene la capacità aggiornata.",(167,171)),
    ]:
        beat(t,title,text,getline_state(step),"Getline",mark)
    title="sscanf · Dai caratteri ai valori"
    def scan(value,format_, vars_, output=""):
        o={"text":box(455,105,value,BLUE,670),"fmt":box(455,221,format_,AMBER,670)}
        connect(o,"fmtflow","text","fmt",BLUE)
        for i,item in enumerate(vars_):
            x=455+(i-(len(vars_)-1)/2)*245
            o[f"v{i}"]=box(x,390,item,GREEN,215)
            o[f"ptr{i}"]=arrow((x,261),(x,350),GREEN)
        if output:
            o["ret"]=label(455,510,output,GREEN,28)
        return o
    beat(638.8,title,"La stringa buffer è il primo argomento. Il formato guida la lettura.",
         scan("p sp 6 7","p sp %d %d",()),"ScanHeader",(174,))
    beat(658.7,title,"Le parti letterali devono corrispondere. I due %d fanno leggere interi.",
         scan("p sp  6  7","p sp %d %d",()),"ScanHeader",(174,))
    beat(699.8,title,"Gli interi estratti vengono scritti in nodi e archi.",
         scan("p sp  6  7","p sp %d %d",("nodi = 6","archi = 7")),"ScanHeader",(174,))
    beat(711.0,title,"Due assegnamenti riusciti attivano il ramo che crea il grafo.",
         scan("p sp  6  7","p sp %d %d",("nodi = 6","archi = 7"),"sscanf → 2    crea_grafo(...)"),
         "ScanHeader",(174,179))
    beat(724.4,title,"Una riga a u v w viene letta dal secondo formato.",
         scan("a  1  2  17","a %d %d %d",()),"ScanEdge",(181,))
    beat(730.6,title,"Tre assegnamenti riusciti identificano estremi e peso dell’arco.",
         scan("a  1  2  17","a %d %d %d",("u = 1","v = 2","w = 17"),"sscanf → 3"),"ScanEdge",(181,188))
    beat(736.6,title,"Il grafo riceve l’arco nella hash e aggiorna le due liste dei vicini.",
         scan("a  1  2  17","a %d %d %d",("u = 1","v = 2","w = 17"),"arco(1,2,17) → hash e vicini"),
         "ScanEdge",(188,189,191))
    beat(741.3,title,"Il ciclo riparte dalla riga successiva fino all’EOF.",
         getline_state(3)|{"eof":label(671,551,"EOF → −1",AMBER,31)},"Getline",(171,))


def hash_and_neighbors():
    title="Inserire un arco nella tabella hash"
    def bucket(mode):
        view={f"b{i}":box(230+i*102,172,str(i),GREEN if i==1 else BLUE,58,50) for i in range(5)}
        view["a"]=box(335 if mode>=2 else 675,315,"arco (1,2)",GREEN if mode>=2 else BLUE,186)
        if mode>=2:
            connect(view,"head","b1","a",GREEN)
        if mode>=3:
            view["b"]=box(675,315 if mode>=4 else 450,"arco (5,6)",AMBER,186)
            if mode>=4:
                connect(view,"chain","a","b",GREEN)
        view["note"]=label(455,516,"hashsize = 5 · indice = ((u + v) × v) mod 5",MUTED,24)
        return view
    beat(756.4,title,"L’arco ha un bucket calcolato a partire dai suoi due estremi.",bucket(0),"InserimentoHash",(21,))
    beat(775.3,title,"Per l’arco (1,2) l’indice di questo esempio è 1.",bucket(1),"HashIndex",(141,142))
    beat(778.9,title,"Il bucket 1 è vuoto: archiHash[1] riceve il puntatore al primo arco.",bucket(2),"InserimentoHash",(22,24))
    beat(792.6,title,"Un altro arco cade nel bucket 1. Il chaining segue il campo next.",bucket(3),"HashChain",(163,169))
    beat(800.8,title,"Il ramo base del tuo codice collega il nuovo arco in coda al bucket.",bucket(4),"HashChain",(163,165))
    title="Aggiornare le due liste dei vicini"
    def neighbor(step):
        o={"u":box(150,145,"vicini[u]",BLUE,192),"v":box(150,385,"vicini[v]",BLUE,192),
           "old_u":box(488 if step<=1 else 708,145,"vecchia testa",BLUE,205),
           "old_v":box(488 if step<=3 else 708,385,"vecchia testa",BLUE,205)}
        for id_, new, last, limit, y in (("u","v","old_u",2,145),("v","u","old_v",4,385)):
            if step>=limit:
                key=f"new_{id_}"
                o[key]=box(445,y,f"id = {new}",GREEN,165)
                connect(o,id_+":head",id_,key,GREEN)
                connect(o,id_+":next",key,last,GREEN)
            else:
                connect(o,id_+":head",id_,last)
        if step==1:
            pointers(o,[("tmp_u","old_u",AMBER),("tmp_v","old_v",AMBER)])
        return o
    beat(810,title,"Un arco non orientato modifica la lista di entrambi gli estremi.",neighbor(0),"HeadInsert",(49,52))
    beat(843.7,title,"tmp_u e tmp_v conservano le due teste precedenti.",neighbor(1),"HeadInsert",(54,))
    beat(860.2,title,"Il nuovo elemento v diventa la testa della lista di u. Il suo next conserva la vecchia lista.",
         neighbor(2),"HeadInsert",(55,57))
    beat(876.9,title,"Il ramo simmetrico mette u in testa ai vicini di v.",neighbor(4),"HeadInsert",(56,58))
    title="Aliasing · Due puntatori, un campo msf"
    def alias(stage):
        o={"arc":box(456,104,"Hash · arco (u,v)",BLUE,326),
           "weight":box(655,232,"weight",BLUE,200),
           "msf":box(337,232,"msf = "+("true" if stage>=3 else "false"),GREEN if stage>=3 else AMBER,276),
           "u":box(232,462,"vicini[u] · id=v",BLUE,280),
           "v":box(681,462,"vicini[v] · id=u",BLUE,280)}
        if stage>=2:
            connect(o,"u_msf","u","msf",GREEN if stage>=3 else AMBER)
            connect(o,"v_msf","v","msf",GREEN if stage>=3 else AMBER)
            o["address"]=label(467,343,"e->msf → &a->msf",GREEN if stage>=3 else AMBER,24)
        return o
    beat(882.7,title,"La hash conserva l’arco. Le liste conservano gli elementi dei vicini.",alias(0),"Alias",(17,24,25))
    beat(921.3,title,"id e w sono valori nell’elemento della lista.",alias(1),"Alias",(24,25))
    beat(934.5,title,"Il campo e->msf è un puntatore al booleano dell’arco nella hash.",alias(2),"Alias",(26,))
    beat(967.7,title,"Dopo la scrittura di a->msf nella hash, entrambe le liste leggono true dallo stesso indirizzo.",
         alias(3),"Kruskal",(32,))
    title="Inserire in testa, ordinare dopo"
    in_order=sequence((8,3,7,4,9,2,6,5),290)
    sorted_=sequence((2,3,4,5,6,7,8,9),290,color=GREEN)
    beat(1001.8,title,"Durante il caricamento l’inserimento in testa richiede un numero costante di collegamenti.",
         in_order | {"caption":label(455,460,"Inserimento in testa · O(1) per voce",GREEN)},
         "HeadInsert",(54,55,57))
    beat(1040.9,title,"Una volta finito il parsing, si ordinano le liste di adiacenza.",
         sorted_ | {"caption":label(455,461,"ordinamento di ogni lista",GREEN)},
         "OrdinaVicini",(97,107,108))
    scan=dict(in_order)
    pointers(scan,[("scansione", "node:7", AMBER)])
    beat(1057.3,title,"L’inserimento ordinato richiederebbe una scansione fino alla posizione di inserimento.",
         scan,"OrdinaVicini",(107,))
    beat(1145,title,"Con l’inserimento in testa il lavoro di ordinamento è concentrato nel merge sort.",
         in_order,"OrdinaVicini",(107,108))


ORDER=(8,3,7,4,9,2,6,5)


def list_demo():
    title="Merge sort · Trovare il punto medio"
    def chain_at(s=None,f=None):
        x=sequence(ORDER,290)
        tags=[("a","node:8",GREEN)] if s is None else [("slow_ptr",f"node:{s}",GREEN),("fast_ptr",f"node:{f}",AMBER)]
        return pointers(x,tags)
    beat(1164,title,"a punta alla testa di una lista concatenata di otto nodi.",chain_at(),"MergeSort",(59,))
    beat(1183.9,title,"Una lista vuota o con un solo elemento è già ordinata.",chain_at(),"MergeSort",(61,63))
    beat(1198.2,title,"Per una lista più lunga, find_mid cerca il punto di separazione.",chain_at(),"MergeSort",(65,))
    beat(1240.8,title,"slow_ptr parte da 8, fast_ptr da 3. A ogni iterazione fanno uno e due passi.",
         chain_at(8,3),"TrovaCentro",(12,13,16,17))
    for t,s,f in [(1280.9,3,4),(1286.9,7,2),(1292.1,4,5)]:
        beat(t,title,f"slow_ptr → {s}    fast_ptr → {f}",chain_at(s,f),"TrovaCentro",(16,17))
    beat(1297.4,title,"Il successore di 5 è NULL. find_mid restituisce il nodo 4.",
         chain_at(4,5)|{"stop":label(775,430,"fast_ptr->next = NULL",AMBER,24)},"TrovaCentro",(15,19))
    title="Merge sort · Separare le liste"
    joined=pointers(sequence(ORDER,315),[("a","node:8",BLUE),("mid","node:4",AMBER),("b","node:9",GREEN)])
    split=sequence(ORDER[:4],194)|sequence(ORDER[4:],408)
    pointers(split,[("a","node:8",BLUE),("mid","node:4",AMBER),("b","node:9",GREEN)])
    split["null"]=box(690,194,"NULL",AMBER,100,54)
    connect(split,"node:4:next","node:4","null",AMBER)
    beat(1307.7,title,"b salva la testa della metà destra prima che venga spezzato il collegamento.",joined,"MergeSort",(65,66))
    beat(1322.8,title,"mid->next = NULL cambia un solo puntatore e separa le due liste.",split,"MergeSort",(67,))
    small={"root":box(455,90,"8  3  7  4  9  2  6  5",BLUE,522),
           "left":box(245,233,"8  3  7  4",BLUE,299),"right":box(659,233,"9  2  6  5",GREEN,299)}
    connect(small,"l","root","left",BLUE)
    connect(small,"r","root","right",GREEN)
    beat(1333.6,title,"Le due chiamate ricorsive lavorano sulle due metà.",small,"MergeSort",(68,69))
    for i, values in enumerate(("8·3","7·4","9·2","6·5")):
        k=f"pair{i}"
        small[k]=box(132+i*214,385,values,BLUE if i<2 else GREEN,145)
        connect(small,"p"+k,"left" if i<2 else "right",k)
    for i,value in enumerate(ORDER):
        k=f"single{i}"
        small[k]=box(80+i*107,524,value,BLUE if i<4 else GREEN,62,49)
        connect(small,"s"+k,f"pair{i//2}",k)
    beat(1341.5,title,"La divisione termina sui singoli nodi. La risalita li fonde in liste sempre più grandi.",
         small,"MergeSort",(61,63,71))
    title="Merge · Fondere 8 e 3"
    beat(1362.8,title,"Le due liste di ingresso sono già ordinate, ciascuna contiene un solo nodo.",
         merge_state([8],[3],[],False),"FondiListe",(27,28))
    beat(1384.6,title,"dummy è il nodo temporaneo. i e j puntano alle due teste. ptr_dummy tiene la coda.",
         merge_state([8],[3],[],True),"FondiListe",(26,27,28,29,30))
    beat(1432.9,title,"Confronto 8 < 3. Il ramo else seleziona il nodo 3.",
         merge_state([8],[3],[],True,compare=True),"FondiListe",(31,33,38))
    beat(1453.2,title,"La coda collega il nodo 3. j avanza e raggiunge NULL.",
         merge_state([8],[],[3],True,tail_is_dummy=True),"FondiListe",(40,41))
    beat(1462.4,title,"ptr_dummy avanza alla nuova coda della lista ordinata.",
         merge_state([8],[],[3],True),"FondiListe",(43,))
    beat(1484.5,title,"Il residuo contiene 8. dummy.next restituisce la testa 3.",
         merge_state([],[],[3,8],True),"CodaMerge",(45,47,57))
    title="Merge · Fondere 3→8 e 4→7"
    cases=[
        (1504.7,[3,8],[4,7],[],True,False,"i punta a 3, j a 4 e ptr_dummy al nodo fittizio.","FondiListe",(27,28,29)),
        (1526.9,[3,8],[4,7],[],True,True,"3 < 4. Il prossimo nodo da collegare è 3.","FondiListe",(33,35)),
        (1536,[8],[4,7],[3],True,False,"3 entra nella lista ordinata. i avanza a 8.","FondiListe",(35,36,43)),
        (1580.6,[8],[4,7],[3],True,True,"Ora il confronto è 8 < 4. Vince 4.","FondiListe",(33,40)),
        (1589.7,[8],[7],[3,4],True,False,"Il successore di 3 viene aggiornato a 4. j avanza a 7.","FondiListe",(40,41,43)),
        (1609.4,[8],[7],[3,4],True,True,"Ora il confronto è 8 < 7. Vince 7.","FondiListe",(33,40)),
        (1619.9,[8],[],[3,4,7],True,False,"7 si collega a 4. j arriva a NULL.","FondiListe",(40,41,43)),
        (1648.6,[],[],[3,4,7,8],True,False,"Resta 8. Dopo l’ultimo aggancio, dummy.next punta a 3.","CodaMerge",(45,47,57)),
    ]
    for t,a,b,done,dummy,compare,note,code,marks in cases:
        beat(t,title,note,merge_state(a,b,done,dummy,compare=compare),code,marks)
    title="Merge · Risalita fino alla lista ordinata"
    left,right=[3,4,7,8],[2,5,6,9]
    rest=(left[:],right[:])
    done=[]
    for i,t in enumerate((1664.5,1665.8,1667.1,1668.4,1669.7,1671.0,1672.3,1673.6)):
        a,b=rest
        if not b or a and a[0]<b[0]:
            done.append(a.pop(0))
            code,mark="FondiListe",(33,35,36,43)
        else:
            done.append(b.pop(0))
            code,mark="FondiListe",(33,40,41,43)
        beat(t,title,f"Ultima fusione · Prefisso ordinato: {' → '.join(map(str,done))}.",
             merge_state(a,b,done,True),code,mark)
    title="Il grafo è pronto per Kruskal"
    view=sequence((2,3,4,5,6,7,8,9),312,color=GREEN)
    beat(1678,title,"Le liste ordinate sono pronte. La hash continua a contenere gli stessi archi.",view,"OrdinaVicini",(107,108))
    beat(1700.1,title,"Dalle strutture del grafo si passa alla costruzione della foresta.",view,"FinalOutput",(199,201))


def merge_state(a,b,done,dummy,compare=False,tail_is_dummy=False):
    view=sequence(a,150,x=224,step=72,color=BLUE,w=53)|sequence(b,150,x=682,step=72,color=AMBER,w=53)
    if a:
        pointers(view,[("i",f"node:{a[0]}",BLUE)])
    else:
        view["i"]=label(224,150,"i = NULL",MUTED,24)
    if b:
        pointers(view,[("j",f"node:{b[0]}",AMBER)])
    else:
        view["j"]=label(682,150,"j = NULL",MUTED,24)
    if compare and a and b:
        view["compare"]=label(455,252,f"{a[0]} < {b[0]}   →   {min(a[0],b[0])}",TEXT,37)
    if done or dummy:
        x=489 if len(done)>6 else 503
        view.update(sequence(done,402,x=x,step=80,color=GREEN,w=58))
    if dummy:
        view["dummy"]=box(100,402,"dummy",MUTED,w=125,h=57)
        if done:
            connect(view,"dummy:next","dummy",f"node:{done[0]}",GREEN)
        tail="dummy" if not done or tail_is_dummy else f"node:{done[-1]}"
        pointers(view,[("ptr_dummy",tail,GREEN)],78)
    view["legend"]=label(454,550,"Lista ordinata in costruzione",MUTED,25)
    return view


def union_find():
    title="Union-Find · Insiemi disgiunti"
    def singles(nodes, highlight=()):
        o=sequence(nodes,258,color=BLUE,w=112,links=False,step=200)
        for node in nodes:
            key=f"node:{node}"
            x,y,*_=o[key][1]
            o[key]=box(x,y,node,GREEN if node in highlight else BLUE,78,78,kind="node")
            o[f"data:{node}"]=label(x,350,f"padre = {node} · rango 0",BLUE,20)
            o[f"self:{node}"]=arrow((x+44,y+30),(x+40,y-35),GREEN)
        return o
    beat(1708.3,title,"La struttura disjoint-set rappresenta ciascun insieme come un albero.",
         singles(("a","b","c","d")),"MakeSet",(23,))
    beat(1743.3,title,"make_set crea un nodo, lo rende padre di sé stesso e inizializza rango e minimo.",
         singles(("a","b","c","d"),("a",)),"MakeSet",(27,30,31,32,33))
    beat(1764.7,title,"find_set restituisce la radice della componente.",
         singles(("a","b","c","d"),("a",)),"PathCompression",(44,46,51))
    beat(1785.0,title,"union_set può collegare gli alberi di due insiemi distinti.",
         singles(("a","b","c","d"),("b","c")),"RadiciUguali",(72,73,75))
    title="Path compression · Dalla catena alla radice"
    def compression(stage, selected=()):
        names=("a","b","c","d")
        points=((142,306),(349,306),(555,306),(754,306)) if stage<2 else ((167,427),(447,427),(727,427),(447,117))
        o={n:box(x,y,n,GREEN if n in selected else BLUE,76,76,kind="node")
           for n,(x,y) in zip(names,points)}
        for src,target in (("a","b"),("b","c"),("c","d")):
            new="d" if stage>=2 else target
            connect(o,src+"parent",src,new,GREEN if stage>=2 else AMBER if stage else MUTED)
        x,y,*_=o["d"][1]
        o["root"]=label(x,y-67,"radice",GREEN,25)
        return o
    beat(1801.1,title,"La compressione del cammino opera dentro find_set.",compression(0),"PathCompression",(41,44))
    beat(1832.1,title,"La chiamata parte da a e segue i puntatori ai padri.",compression(0,("a",)),"PathCompression",(44,46))
    beat(1838.1,title,"La ricerca visita b, poi c.",compression(1,("a","b","c")),"PathCompression",(46,))
    beat(1842.4,title,"d è la radice: il suo puntatore padre punta a sé stessa.",
         compression(1,("d",)),"PathCompression",(44,51))
    beat(1853.8,title,"Al ritorno della ricorsione, i puntatori visitati vengono ricollegati a d.",
         compression(2,("d",)),"PathCompression",(46,47))
    beat(1861.6,title,"La ricerca successiva da b raggiunge d con un solo collegamento.",
         compression(2,("b","d")),"PathCompression",(46,47))
    title="Union by rank · Quale radice diventa padre?"
    def rank(stage,tie=False):
        o={"rx":box(230,193,"rx · rango "+("2" if tie else "1"),BLUE,240),
           "ry":box(685,193,"ry · rango "+("3" if tie and stage else "2"),GREEN,240),
           "x":box(230,380,"x",BLUE,95),"y":box(685,380,"y",GREEN,95)}
        connect(o,"x-parent","x","rx",BLUE)
        connect(o,"y-parent","y","ry",GREEN)
        if stage:
            connect(o,"rx-parent","rx","ry",GREEN)
            o["comparison"]=label(460,490,"Pareggio: incrementa il rango di ry" if tie else "rx diventa figlio di ry",GREEN,26)
        return o
    beat(1915.6,title,"L’euristica usa il rango delle radici per decidere il verso del collegamento.",
         rank(0),"UnionByRank",(81,90,91))
    beat(1937.5,title,"La radice con rango minore viene collegata a quella con rango maggiore.",
         rank(1),"UnionByRank",(81,90))
    beat(1966.3,title,"Prima dell’unione, find_set risale da x e y alle rispettive radici.",
         rank(0),"RadiciUguali",(72,73))
    beat(1982.8,title,"Il confronto riguarda rx->rango e ry->rango.",
         rank(1),"UnionByRank",(81,90))
    beat(1990.5,title,"Nel ramo del tuo codice per ranghi uguali, rx diventa figlio di ry e il rango di ry aumenta.",
         rank(1,True),"UnionByRank",(90,91,92))
    title="Il minimo della componente vive nella radice"
    def minimum(stage):
        o={"rx":box(230,184,"rx · min = "+("-1" if stage>=3 else "2"),AMBER,248),
           "ry":box(680,184,"ry · min = "+("2" if stage>=2 else "7"),GREEN,248),
           "x":box(230,341,"ID 2",AMBER,112),"y":box(680,341,"ID 7",BLUE,112),
           "arr":box(455,506,"g->cCon[i] = "+("2" if stage>=2 else "min della radice"),GREEN,480)}
        connect(o,"x-parent","x","rx",AMBER)
        connect(o,"y-parent","y","ry",BLUE)
        if stage>=2:
            connect(o,"join","rx","ry",GREEN)
            connect(o,"minout","ry","arr",GREEN)
        return o
    beat(1993.8,title,"Il minimo della componente è un’informazione distinta dal rango.",minimum(0),"RankMin",(84,85,93,94))
    beat(2022.7,title,"Il minimo viene usato come identificatore della componente in cCon.",minimum(1),"ComponentArray",(27,28))
    beat(2086.0,title,"Si confrontano i minimi delle due radici prima di aggiornare il valore conservato.",
         minimum(1),"RankMin",(84,85,93,94))
    beat(2095.7,title,"ry resta la radice e il suo minimo passa da 7 a 2.",minimum(2),"RankMin",(90,93,94))
    beat(2099.8,title,"Nel tuo codice, la radice che perde l’unione riceve min = −1.",minimum(3),"RankMin",(95,))


PROJECT_EDGES = (("1","2",17),("1","3",10),("2","4",2),("3","5",0),("4","6",3),("2","5",1),("5","6",20))
PROJECT_NODES = tuple("1234560")
PROJECT_POINTS = ((151,94),(440,94),(151,336),(735,94),(440,336),(735,336),(849,237))


def kruskal():
    title="Kruskal · Dalle componenti alla foresta"
    sorted_edges=sorted(PROJECT_EDGES,key=lambda edge:edge[2])
    def state(selected=(),active=(),rejected=(),q=-1,groups=None,show_cost=True):
        o=graph(PROJECT_NODES,PROJECT_POINTS,PROJECT_EDGES,selected,active,rejected,groups=groups)
        for i,(a,b,w) in enumerate(sorted_edges):
            color=GREEN if a+b in selected else RED if a+b in rejected else AMBER if i==q else MUTED
            o[f"order{i}"]=box(133+i*107,463,w,color,74,54)
        o["order"]=label(455,414,"archi_ordinati · pesi crescenti",BLUE,24)
        if show_cost:
            cost=sum(w for a,b,w in PROJECT_EDGES if a+b in selected)
            o["cost"]=label(455,552,f"costoMSF = {cost}     numCoCo = {7-len(selected)}",GREEN,29)
        return o
    beat(2119.9,title,"All’inizio ogni nodo è una componente. L’esempio mostra anche il vertice isolato 0.",state(),"Kruskal",(21,))
    beat(2148.7,title,"Gli archi vengono portati in un array e ordinati per peso crescente.",
         state(),"OrdinaArchi",(75,77,78))
    beat(2158.2,title,"Il ciclo prende un arco alla volta. Il primo candidato ha peso 0.",
         state(active=("35",),q=0),"Kruskal",(24,26,27))
    color1={n:BLUE for n in PROJECT_NODES}
    color1.update({"3":GREEN,"5":AMBER})
    beat(2163.3,title,"Per il candidato 3–5, i due estremi appartengono a componenti distinte.",
         state(active=("35",),q=0,groups=color1),"Kruskal",(27,28))
    color1["5"]=GREEN
    beat(2179.3,title,"union_set restituisce 1. L’arco entra nella foresta e il campo msf diventa true.",
         state(("35",),q=0,groups=color1),"Kruskal",(28,30,32))
    beat(2183.4,title,"costoMSF somma il peso. numCoCo diminuisce di uno.",
         state(("35",),q=0,groups=color1),"Kruskal",(33,34))
    chosen=["35"]
    parent={n:n for n in PROJECT_NODES}
    parent["3"]="5"
    colors=(BLUE,GREEN,AMBER,"#c4a0ff","#7ae5e5",RED,"#d6d580")
    def root(n):
        while parent[n]!=n:
            n=parent[n]
        return n
    for i, t in enumerate((2184.7,2185.3,2185.9,2186.5,2187.1,2188.0),1):
        a,b,w=sorted_edges[i]
        u,v=root(a),root(b)
        if u!=v:
            parent[u]=v
            chosen.append(a+b)
            cue=f"Arco {a}–{b}, peso {w} · Aggiunto alla foresta."
            focus=(28,32,33,34)
            rejects=()
        else:
            cue=f"Arco {a}–{b}, peso {w} · Gli estremi sono già connessi. Aggiungerlo chiuderebbe un ciclo."
            focus=(28,30)
            rejects=(a+b,)
        groups={n:colors[PROJECT_NODES.index(root(n))] for n in PROJECT_NODES}
        beat(t,title,cue,state(tuple(chosen),q=i,rejected=rejects,groups=groups),"Kruskal",focus)
    title="Aggiornare l’array delle componenti"
    def components(step):
        o={"node":box(235,130,"nodi[i]",BLUE,235),
           "root":box(671,130,"find_set(current)",BLUE,326),
           "min":box(671,278,"radice->min",GREEN,258),
           "out":box(235,278,"g->cCon[i]",GREEN,213)}
        connect(o,"find","node","root",BLUE)
        if step>=1:
            connect(o,"read","root","min",GREEN)
        if step>=2:
            connect(o,"assign","min","out",GREEN)
            for i,n in enumerate((0,1,1,1,1,1,1)):
                o[f"comp:{i}"]=box(153+i*101,474,n,GREEN,70,53)
            o["array"]=label(455,411,"cCon[0] … cCon[6]",BLUE,28)
        return o
    beat(2189.5,title,"Dopo la costruzione della foresta, il ciclo aggiorna cCon.",components(0),"ComponentArray",(23,25))
    beat(2207.3,title,"Per ogni vertice si recupera la radice dell’insieme.",components(0),"ComponentArray",(25,27))
    beat(2222.9,title,"Si legge il minimo conservato nella radice.",components(1),"ComponentArray",(27,))
    beat(2228.5,title,"Si copia quel minimo nell’elemento corrispondente di cCon.",components(2),"ComponentArray",(28,))


def cut_property():
    title="Proprietà del taglio · La scelta sicura"
    graph_edges=(("a","b",1),("c","d",2),("a","c",5),("a","d",3),("b","d",3))
    names=tuple("abcd")
    points=((257,125),(257,413),(653,125),(653,413))
    groups={"a":BLUE,"b":BLUE,"c":AMBER,"d":AMBER}
    def cut(stage=0,selected=("ab","cd"),marked=(),bad=(),caption=""):
        o=graph(names,points,graph_edges,selected,marked,bad,groups)
        if stage>=1:
            for i,y in enumerate(range(69,494,23)):
                o[f"cut{i}"]=arrow((454,y),(454,y+11),"#78889d",directed=False)
            o["left"]=label(257,507,"S = {a,b}",BLUE,28)
            o["right"]=label(653,507,"V − S = {c,d}",AMBER,28)
        if caption:
            o["caption"]=label(455,565,caption,GREEN if not bad else RED,31)
        return o
    beat(2234.9,title,"Quale proprietà matematica rende sicura la scelta greedy di Kruskal?",cut())
    beat(2270.1,title,"A è un insieme di archi già selezionati, contenuto in almeno un MST.",cut(caption="A = {ab, cd}"))
    beat(2296.3,title,"Il taglio divide i vertici in S e V − S.",cut(1))
    beat(2308.1,title,"Il taglio rispetta A. Entrambi gli archi già scelti restano all’interno delle rispettive parti.",cut(1))
    beat(2312.7,title,"Attraversano il taglio tre archi di peso 5, 3 e 3. I due archi di peso 3 sono leggeri.",
         cut(1,marked=("ac","ad","bd")))
    beat(2333.5,title,"Scegliendo b–d (peso 3) otteniamo un MST di costo 6.",
         cut(1,selected=("ab","cd","bd"),caption="1 + 2 + 3 = 6"))
    beat(2343.4,title,"Controesempio dell’allegato · Scegliere a–c (peso 5) produce un albero di costo 8.",
         cut(1,selected=("ab","cd"),bad=("ac",),caption="1 + 2 + 5 = 8"))
    beat(2353.2,title,"Con b–d già selezionato, lo stesso taglio attraversa un arco di A.",
         cut(1,selected=("ab","cd"),bad=("bd",)))
    beat(2361.5,title,"Aggiungere l’altro arco di peso 3 chiuderebbe il ciclo a → b → d → a.",
         cut(1,selected=("cd",),bad=("ab","bd","ad"),caption="a → b → d → a"))
    title="Perché la scelta di Kruskal è ottima"
    beat(2375.8,title,"Gli archi già selezionati connettono tutti i vertici dentro ciascuna componente.",cut(caption="A = {ab, cd}"))
    beat(2403.8,title,"Partendo da a, gli archi di A raggiungono il gruppo {a,b}. Questo insieme diventa S.",cut(1))
    beat(2428.0,title,"Un arco di A tra i due gruppi li avrebbe già uniti. Il taglio così costruito rispetta A.",cut(1))
    beat(2473.3,title,"Serve l’arco più leggero che attraversa il taglio.",cut(1,marked=("ad","bd")))
    beat(2489.6,title,"L’ordine crescente esclude un candidato attraversante più leggero rimasto indietro.",
         cut(1,marked=("ad","bd"),caption="3, 3, 5"))
    beat(2511.0,title,"L’arco b–d è sicuro. La nuova foresta parziale è ancora contenuta in almeno un MST.",
         cut(1,selected=("ab","cd","bd"),caption="Costo totale 6"))
    beat(2534.9,title,"L’invariante resta vero dopo aver aggiunto l’arco u–v.",
         cut(1,selected=("ab","cd","bd"),caption="A ∪ {b–d}"))
    title="Il risultato della parte sequenziale"
    o={"arcs":box(160,270,"nArchi",BLUE,230),"comp":box(453,270,"numCoCo",BLUE,245),
       "cost":box(746,270,"costoMSF",GREEN,245)}
    for x,name in ((160,"arcs"),(453,"comp"),(746,"cost")):
        o[name+":out"]=arrow((x,307),(x,398),GREEN)
    o["stdout"]=box(454,451,"standard output",GREEN,633)
    beat(2565.1,title,"L’output porta, nell’ordine, numero di archi, componenti connesse e costo della MSF.",
         o,"FinalOutput",(201,203))
    beat(2577.7,title,"Si chiude la parte sequenziale del progetto.",o,"FinalOutput",(203,))


def build():
    fiber()
    structures()
    input_parsing()
    hash_and_neighbors()
    list_demo()
    union_find()
    kruskal()
    cut_property()
