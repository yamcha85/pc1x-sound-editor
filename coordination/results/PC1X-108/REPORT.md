# PC1X-108 — Provenienza del selettore di risorsa

**GO strutturale sul percorso eseguito nel replay PC1 OS 2.02.** Nei tre testimoni PC1X-073, incluso il riservato, il campo principale BE16 a −20 dal gruppo DSP coincide 3/3 con l'ID dell'oggetto di famiglia 133 raggiunto. Campo secondario, endian invertito e altri due Program danno ciascuno 0/3 corrispondenze per il controllo pertinente.

Il replay collega la lettura della word nel Program alla sua scrittura nel layer compilato. Il callback legge quella stessa cella con entrambi i byte attribuiti alla scrittura precedente. Il codice sottrae la base del directory di famiglia, controlla il limite e usa l'indice per leggere il puntatore al record ROM. La verifica controlla valore, ampiezza, identità dei writer, indirizzo della cella indicizzata, puntatore e appartenenza alla famiglia 133. La cache di directory è costruita dal modello PC1X-066 sui record delimitati, con associazione famiglia/cache verificata nel codice di avvio. La traccia è una ricostruzione offline del percorso, soggetta alle condizioni e al sottoinsieme di istruzioni del replay.

| Controllo nel modello | Risultato |
|---|---:|
| Baseline con origine, cella e lookup verificati | 3/3 |
| Sostituzione in memoria della word principale con un ID già osservato della stessa famiglia | 3/3 selezionano il record atteso differente |
| Sostituzione del byte basso del campo secondario con lo stesso ID | 3/3 mantengono il record principale originale |

Le varianti esistono soltanto nell'immagine del replay in memoria. L'origine del campo, la selezione di un record della famiglia e i controlli sono verificati per questi tre casi e questa esecuzione modellata. L'identità musicale della famiglia, i campioni, il comportamento OS 1.01 e la scrivibilità rimangono ignoti. Le tracce dettagliate e gli indirizzi restano locali.
