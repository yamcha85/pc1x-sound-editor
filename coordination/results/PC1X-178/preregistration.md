# PC1X-178 — Preregistrazione

Il protocollo è stato fissato nella scheda `coordination/tasks/PC1X-178-release1-consumer-continuation.md`, commit `c06528b980a00f717322595b7c8d5c7e68d73005`, prima del replay riuscito. Questo file ne registra la versione immutabile; non aggiunge soglie o interpretazioni dopo l'esecuzione.

## Domanda e predizioni

Nel percorso Note On OS 2.02 già ancorato da PC1X-120/121, si osserva un read/write distinto della coppia Release1 dopo le prime 40 istruzioni dalla copia? Predizione discriminante: un consumer, se raggiunto nella continuazione, deve produrre almeno un accesso read/write che si sovrapponga alle celle, con indirizzo, larghezza, destinazione e writer verificabili. Un semplice stop del replay, o la sola copia iniziale, non è un consumer.

Il baseline e le varianti già preregistrate (tempo 33, livello adiacente e riscrittura sintetica identica) restano controlli; nessun valore nuovo. La riscrittura sintetica deve cambiare il writer del livello pur mantenendo lo stesso byte.

## Procedura fissata

- Riutilizzare soltanto gli input e i tre testimoni PC1X-121, nonché le quattro condizioni già usate.
- Ricostruire il replay dall'inizio. Confrontare prima ogni istruzione/evento dei primi 40 passi col trace PC1X-121; qualsiasi differenza interrompe la prova.
- Dopo il prefisso identico, seguire al massimo 40 istruzioni addizionali, senza oltrepassare una call non ancorata o un altro confine opaco. Eseguire due passate e richiedere risultati identici.
- Arrestarsi al primo accesso distinto, sovrascrittura, stato/istruzione ignoti, confine non ancorato o budget. Nessuna inferenza su unità, formula temporale, Natural, Note Off o audio.
- Input, script e trace grezzi restano local-only; nessun hardware, TX, serializer o promozione allowlist.
