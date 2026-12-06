# PC1X-137 — Brevetti del motore di sintesi

**Esito:** due famiglie riconducibili a Young Chang o Kurzweil descrivono meccanismi abbastanza specifici per formulare prove discriminanti. Il legame con il motore PC1/PC2, le strutture Program e il compilatore nativo resta aperto. La [scheda comparativa](summary.md) registra priorità, assegnatari, citazioni ed esclusioni.

Base `77225d38f6ee17d66ffe81bb757e7bee6db0c5d4`. Criteri fissati in [preregistration.md](preregistration.md). La ricerca usa le rivendicazioni, le figure e la descrizione originale, verificando separatamente i dati bibliografici.

## US6806413B1 · Oscillatore con forma continua

Le rivendicazioni 1 e 6 riguardano un oscillatore digitale audio con controllo continuo della forma. La descrizione e le figure 1 e 3 separano l'incremento della fase dal parametro di forma e illustrano un percorso di calcolo con logaritmo e antilogaritmo. La priorità 2002 rende il brevetto pertinente alla finestra PC1/PC2. L'appartenenza a Young Chang e la cronologia lasciano aperti prodotto, chip e implementazione. La novità rispetto ai lavori 033/064/065/127 è un criterio numerico da cercare oltre alla geometria di un oggetto o al nome di una Shape. [Brevetto originale, riv. 1 e 6, figg. 1 e 3](https://patentimages.storage.googleapis.com/27/bb/c8/c7e18ad275d402/US6806413.pdf) · [Scheda e citazioni](https://patents.google.com/patent/US6806413B1/en)

**Prova discriminante.** In un futuro percorso con produttore, oscillatore e consumatore ancorati, fissare l'incremento di fase e variare soltanto il candidato parametro di forma. Il modello predice un coefficiente indipendente usato nel calcolo di trasformazione della fase, coerente con una funzione della stessa classe. Un parametro che seleziona soltanto fra routine Shape discrete smentisce questa interpretazione per quel percorso. La mera presenza di una look-up table o di un'etichetta GUI è insufficiente.

## US4833963A · Controllo dei parziali e percorso dati

La figura 1 e la descrizione illustrano un host collegato a due processori di controllo dei parziali e a un percorso dati separato, con incrementi di fase e inviluppo mantenuti per singolo parziale. L'unica rivendicazione riguarda la riduzione della larghezza di parola attraverso compensazione dell'errore. La separazione host/controllo/percorso dati appartiene alla descrizione dell'esempio. Aggiunge un confronto storico all'audit dei bus. Le denominazioni dei blocchi del brevetto lasciano aperta l'identità dei componenti MABEL/LISA. [Brevetto originale, fig. 1 e rivendicazione](https://patentimages.storage.googleapis.com/05/5c/5b/2bacab9fdce376/US4833963.pdf) · [Scheda e famiglia](https://patents.google.com/patent/US4833963A/en)

**Prova discriminante.** Dopo avere identificato il produttore nativo e la destinazione effettiva di un parametro, cercare separatamente il consumatore che mantiene la fase o l'inviluppo della stessa voce. Trasferire una volta un incremento a un dispositivo e osservarne l'accumulazione autonoma distinguerebbe la divisione di lavoro dall'accumulo dello stato nella CPU. Lo stesso stato con aggiornamento ripetuto e consumo entrambi radicati sulla CPU smentirebbe l'analogia per quel percorso.

## Provenienza e limiti

Google Patents ha fornito metadati, famiglia e citazioni. Le due scansioni dei brevetti corrispondenti sono state lette tramite il mirror del documento originale. I tentativi diretti tramite gli endpoint PDF USPTO e tramite Espacenet sono falliti durante la consultazione. I mirror del medesimo brevetto contano come una sola fonte. US5604323A offre un controllo architetturale di un altro assegnatario. La famiglia del brevetto per la meccanica della tastiera è esclusa dal motore di sintesi. La ricerca 135/136 procede separatamente, quindi questo inventario valuta la novità rispetto alla baseline. Il log registra anche gli scarti.
