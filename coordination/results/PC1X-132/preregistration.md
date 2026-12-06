# PC1X-132 — Preregistrazione del passaggio dalla voce a Shape

Base effettiva 25d96f46278ad46b81e23275498dacde539b2152. Verificare hash e disponibilità del grafo 063, mappa 065, tracce 068/129/130 e confini/classificazione 131. Conservare indirizzi, byte e tracce solo in locale. Le previsioni seguenti riguardano il percorso statico e precedono la ricerca.

## Origine, fetch e cursore

Sia V la base scratch della voce del replay 068. La cella del puntatore è P = V + 302, la fase è a P + 12 e la word trasformata a P + 14. Il primo requisito è un fetch lungo a P con il writer nativo 129. Dopo un postincremento di quattro byte A3 deve valere P + 4 all'ingresso del bersaglio Shape. A3 all'ingresso vede quindi la fase a +8, la word a +10 e il prossimo puntatore a +12. I due byte di fase e i due byte della word condividono il writer della copia lunga 129. Il callback di inizializzazione arriva dal flusso compilato e ha un altro writer e un altro valore.

Partire dai writer nativi della struttura voce e dai relativi trasferimenti già risolti o fissati nelle tracce. Cercare al massimo due catene, preferendo un puntatore di continuazione scritto nella voce da un writer ancorato e poi un eventuale passaggio radicato attraverso la struttura proprietaria della voce. Un candidato richiede una radice indipendente, il fetch esatto da P e il trasferimento allo stesso bersaglio con A3 ancora verificabile. Come priorità valgono origine del cursore, writer e target risolti, poi indirizzo crescente. Limiti complessivi di 120 istruzioni statiche e due chiamanti risolti. La somiglianza tra terminazioni serve come riscontro di struttura. Il sito, l'identità della sorgente e il ruolo vanno verificati separatamente.

Verificare il rifiuto di tre casi statici. Un'altra origine con identico valore, A3 post-fetch spostato di due byte e il callback compilato scambiato per il puntatore Shape. I controlli valutano il predicato di ancoraggio, senza simulare il firmware. Se il Gate A fallisce, fermarsi prima dei replay e registrare il prerequisito discriminante.

## Gate B condizionale

Solo con Gate A superato, fissare prima del replay gli operandi e gli indirizzi effettivi delle code 20/21 inclusi indirizzo intermedio, lettura indicizzata, writer e prossimo fetch. Fermarsi davanti a input ignoti, alla prima scrittura discriminante o al fetch finale. Solar Lead 20/0, 21/0, 20/1 e Min Rate variato sono le quattro condizioni principali. Piano & Strings 0/0 e 20/1 è riservato per la previsione nuova con lo stesso ancoraggio. Massimo sette condizioni incluse quelle sintetiche, 80 istruzioni aggiuntive per condizione e un chiamante ulteriore verificabile. Un accesso o aggiornamento singolo lascia aperta la periodicità.

## Controlli geometrici aggiunti dalla scheda del coordinatore

La revisione della scheda in `873ccd564c1a535420217463fd8618d81f7bc150` amplia i controlli del Gate A. Fissare prima del confronto le previsioni della tabella C-PC1X-070 e usare le sei istantanee 132 per le identità e le due copie note. Verificare hash e dimensione degli archivi 131 e 132. Usare gli operandi già decodificati in PC1X-131. Riferire ogni offset all'A3 d'ingresso, sottraendo i quattro byte del fetch iniziale dagli offset misurati rispetto alla cella del puntatore.

Su ciascuna istantanea, confrontare con l'oracolo C-PC1X-070 l'ordine, l'offset e la larghezza degli accessi condizionali della Shape corrispondente. Confermare gli intervalli dei due writer delle copie. Per Shape 0, attendere un solo fetch terminale e zero scritture. Per 20 e 21, attendere le due scritture word negli intervalli fase e valore già copiati. Non attribuire un valore runtime a quei campi.

Per ciascuna istantanea, proiettare tutti gli accessi condizionali con A3 spostato di −4, −2, +2 e +4 byte. L'insieme ordinato di indirizzi, tipi e larghezze deve divergere dall'oracolo. Nei casi 20 e 21 ripetere il confronto sostituendo separatamente ogni scrittura word con una long, mantenendo fermi i cursori e l'altra scrittura. Il confronto deve respingere entrambe le larghezze mutate, anche se la scrittura più larga ricade sui byte del medesimo writer. Il controllo di larghezza sulle scritture è inapplicabile a Shape 0.

Registrare in locale le proiezioni, le identità note dalle copie e i confini di quanto rimane ignoto. I writer delle copie sono osservati. Gli accessi a partire da A3 sono previsioni condizionali. Il follow-up resta entro le due catene e le 104 istruzioni statiche già esaminate. Zero nuovi replay e nessuna nuova ricerca di ingressi.
