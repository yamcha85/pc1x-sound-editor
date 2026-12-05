# PC1X-132 — Preregistrazione del passaggio dalla voce a Shape

Base effettiva 25d96f46278ad46b81e23275498dacde539b2152. Verificare hash e disponibilità del grafo 063, mappa 065, tracce 068/129/130 e confini/classificazione 131. Conservare indirizzi, byte e tracce solo in locale. Le previsioni seguenti riguardano il percorso statico e precedono la ricerca.

## Origine, fetch e cursore

Sia V la base scratch della voce del replay 068. La cella del puntatore è P = V + 302, la fase è a P + 12 e la word trasformata a P + 14. Il primo requisito è un fetch lungo a P con il writer nativo 129. Dopo un postincremento di quattro byte A3 deve valere P + 4 all'ingresso del bersaglio Shape. A3 all'ingresso vede quindi la fase a +8, la word a +10 e il prossimo puntatore a +12. I due byte di fase e i due byte della word condividono il writer della copia lunga 129. Il callback di inizializzazione arriva dal flusso compilato e ha un altro writer e un altro valore.

Partire dai writer nativi della struttura voce e dai relativi trasferimenti già risolti o fissati nelle tracce. Cercare al massimo due catene, preferendo un puntatore di continuazione scritto nella voce da un writer ancorato e poi un eventuale passaggio radicato attraverso la struttura proprietaria della voce. Un candidato richiede una radice indipendente, il fetch esatto da P e il trasferimento allo stesso bersaglio con A3 ancora verificabile. Come priorità valgono origine del cursore, writer e target risolti, poi indirizzo crescente. Limiti complessivi di 120 istruzioni statiche e due chiamanti risolti. La somiglianza tra terminazioni serve come riscontro di struttura. Il sito, l'identità della sorgente e il ruolo vanno verificati separatamente.

Verificare il rifiuto di tre casi statici. Un'altra origine con identico valore, A3 post-fetch spostato di due byte e il callback compilato scambiato per il puntatore Shape. I controlli valutano il predicato di ancoraggio, senza simulare il firmware. Se il Gate A fallisce, fermarsi prima dei replay e registrare il prerequisito discriminante.

## Gate B condizionale

Solo con Gate A superato, fissare prima del replay gli operandi e gli indirizzi effettivi delle code 20/21 inclusi indirizzo intermedio, lettura indicizzata, writer e prossimo fetch. Fermarsi davanti a input ignoti, alla prima scrittura discriminante o al fetch finale. Solar Lead 20/0, 21/0, 20/1 e Min Rate variato sono le quattro condizioni principali. Piano & Strings 0/0 e 20/1 è riservato per la previsione nuova con lo stesso ancoraggio. Massimo sette condizioni incluse quelle sintetiche, 80 istruzioni aggiuntive per condizione e un chiamante ulteriore verificabile. Un accesso o aggiornamento singolo lascia aperta la periodicità.
