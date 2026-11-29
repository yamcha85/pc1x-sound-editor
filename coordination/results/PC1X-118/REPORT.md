# PC1X-118 — Dipendenza fra due segmenti Release compilati

Nel percorso compilatore PC1 OS 2.02, il livello Release1 candidato ha un primo consumo verificato: viene copiato nella cella del livello Release2 candidato quando il byte del tempo Release2 è zero. Questo collega due celle del layer compilato; non è una misura audio o una conversione di tempi in secondi.

| Variante nel replay | Tempo Release1 letto | Livello Release1 finale | Tempo Release2 letto | Livello Release2 dopo la copia | Testimoni |
|---|---:|---:|---:|---:|---:|
| Baseline | 0 | 100 | 0 | 100 | 3/3 |
| Solo tempo Release1 | 33 | 0 | 0 | 0 | 3/3 |
| Solo livello Release1 | 0 | 100 | 0 | 100 | 3/3 |

La variante con tempo 33 usa un codice già osservato nel contesto PC2; è applicata in una copia in memoria e non dimostra un Program valido o una durata fisica. Il controllo sul livello mostra che il valore alternativo viene effettivamente copiato all'inizio, poi sovrascritto dal ramo osservato.

## Due condizioni distinte

Il compilatore copia prima livello e tempo Release1 separatamente. La `move.b` del tempo aggiorna i flag e il salto successivo salta la scrittura di 100 quando il tempo è diverso da zero. Con tempo zero, la scrittura sostituisce il livello precedentemente copiato. Nel tratto immediatamente successivo il compilatore copia il livello e il tempo Release2; il salto condizionato dal **tempo Release2** evita la successiva copia del livello precedente se il tempo non è zero. Tutti i casi dinamici esaminati hanno tempo Release2 zero; il comportamento con tempo Release2 diverso da zero è dedotto dalla sequenza di istruzioni, non sperimentato.

La lettura del livello Release1 e la scrittura nella cella Release2 hanno larghezza un byte. In 3/3 casi per ciascuna delle tre varianti la lettura conserva l'identità dell'ultimo writer atteso e la copia produce lo stesso valore. Un controllo sintetico riscrive immediatamente lo stesso valore prima della lettura: la verifica rileva un writer diverso in 3/3 casi, anche se il dato non cambia. Il primo consumo raggiunto è una **copia tra celle compilate**, non un calcolo di durata o un motore di inviluppo in esecuzione.

La condizione locale è determinata dal byte appena copiato e dai flag della relativa istruzione; la provenienza del flag Natural e l'eventuale selezione del percorso a monte restano ignote. Non generalizzare a tutti i Program, a OS 1.01 o a tutti i valori. Nessun campo è stato promosso alla allowlist.

## Verifica e prossima prova

Il verificatore PC1X-115 e gli hash degli input sono stati controllati. Lo stesso esperimento su tre testimoni, uno riservato, comprende baseline, tempo nonzero, livello adiacente e controllo del writer; due esecuzioni producono trace locali byte-identici. La lettura e la copia avvengono entro i primi passi successivi alla scrittura, prima del ritorno della routine e sotto il limite preregistrato di 60 istruzioni. I trace privati riportano indirizzi, larghezze, valori e writer; nessun dato grezzo viene pubblicato.

La prossima prova discriminante è raggiungere, con provenienza verificata, un consumer runtime delle celle tempo/livello compilate che esegua il calcolo del segmento; fermarsi se la cella è sovrascritta o il contesto resta sconosciuto. La nuova copia tra segmenti non attribuisce unità né comportamento sonoro.

[Preregistrazione](preregistration.md) · [PC1X-115](../PC1X-115/REPORT.md) · [Manifest](manifest.json)
