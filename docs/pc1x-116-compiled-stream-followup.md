# PC1X-116 — Continuazione: stessa uscita compilata, lookup differente

Il confronto degli stessi tre testimoni e delle tre varianti di PC1X-116 rivela un limite più forte della sola uguaglianza iniziale dei due oggetti. Nel modello di compilazione già usato da 068/069, il cambio del solo selettore da 2 a 1 cambia il puntatore scelto, ma **non cambia nessuno dei 350 byte scritti nella regione del flusso compilato** in ciascuno dei tre casi. Sono stati confrontati gli insiemi delle posizioni scritte, i valori finali e le maschere dei bit noti, non semplicemente la lunghezza. Il confronto dell'intero flusso è esplorativo, aggiunto dopo la preregistrazione della prova sul contenuto copiato.

| Variante rispetto al baseline | Lookup del selettore | Differenze nei 350 byte compilati |
|---|---:|---:|
| Solo selettore 2 → 1 | puntatore diverso 3/3 | 0, 0, 0 |
| Solo byte adiacente +31: 0 → 1 | invariato 3/3 | 2, 2, 2 |

Il controllo adiacente era appropriato per il **lookup**, ma non è neutro rispetto all'intero flusso compilato. Chiamarlo un controllo indipendente senza specificare questo limite può far credere che il byte non influenzi la compilazione; i dati lo smentiscono. Non si attribuisce ancora un significato musicale ai due byte modificati nel flusso.

I due valori di selettore, nei percorsi osservati, conducono a oggetti distinti il cui primo long e la word successiva copiati dal compilatore danno gli stessi sei byte scritti; la word può essere combinata con uno stato di registro comune. In tutte e nove le esecuzioni il replay disponibile fino al suo arresto non ha registrato letture che conservino come ultimo writer queste due scritture. Questo è un risultato negativo limitato al percorso riprodotto, non dimostra che le celle non vengano usate in seguito. Il confronto degli oggetti interi e delle loro lunghezze non è stato completato: i confini di quegli oggetti non sono stati verificati indipendentemente, quindi non si deduce che i loro contenuti completi siano identici.

Conseguenza: la selezione di puntatore **non è ancora un cambiamento osservato del Program compilato**, né dimostra un cambiamento di routing o di suono. Le strutture possono differire al di fuori del tratto letto, il modello può omettere percorsi o stato iniziale, e una modifica isolata del selettore non riproduce il cambio multi-campo dell'editor PC2. La stessa uscita in questo modello non prova equivalenza audio sulla PC1X o su altri Program, versioni o condizioni.

## Riproduzione e provenienza

Prerequisiti, immagini, precondizioni e tre testimoni sono gli stessi di PC1X-116 e [PC1X-068](../coordination/results/PC1X-068/REPORT.md). Gli script locali `%LOCALAPPDATA%/Pc1xResearch/PC1X-independent-116/consumer.py` (SHA-256 `2734db1871d06c0cf05ee76e72cbffdc0a2fcd41692a647935b39fd46e72e73a`) e `stream.py` (`311eb1d3812f5702e723fa91c15db8c76e772625cf6e24f51c44bc021cd9be85`) usano gli input controllati per hash dal replay precedente. `stream.py` eseguito due volte produce gli stessi conteggi e la seconda esecuzione contiene asserzioni sui risultati e sull'uguaglianza degli insiemi di posizioni. `consumer.py` controlla l'identità dell'ultimo writer usando gli eventi del replay. Script e indirizzi rimangono locali; non vengono pubblicati firmware o dump.

La [preregistrazione](pc1x-116-lookup-continuation-preregistration.md) fissava un massimo di 40 istruzioni dopo il punto ancorato per un'eventuale continuazione: non è stato condotto un nuovo trace delimitato e contato di questo tipo. Il controllo sul consumer riusa invece il replay esistente e la sua frontiera; non va presentato come una nuova prova completa entro 40 istruzioni. Una prossima prova discriminante richiede identificare in modo indipendente i confini degli oggetti selezionati e un consumer che legga campi distinti, oppure ricostruire uno stato in cui il compilatore li utilizzi, con controllo negativo e arresto su input sconosciuti.
