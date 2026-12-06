# PC1X-132 — Ricostruire il dispatch concatenato della voce dal nuovo ancoraggio Shape (P0)

Owner PC1X Next. Dipendenze 065/068/125/126/128/129/130/131 accepted. Baseline piano d280a4560628c6d318e01051761073b36e0cc619; fissare HEAD effettivo. Obiettivo: individuare il trasferimento nativo che legge il puntatore Shape nella voce e conserva il cursore A3 richiesto dalle sezioni interne appena delimitate. Non ripetere l'audit bootstrap/Note On 130, già NO-GO. La nuova evidenza 131 è la terminazione comune fetch lungo postincrementato + salto indiretto nei tre record Shape famiglia 0x72, e la compatibilità condizionale della geometria di accesso delle code 20/21 con le copie Note On 129. Non dimostra ancora un ingresso eseguibile o la periodicità.

## Gate A — origine del cursore e collegamento fra nodi
1. Verificare hash e disponibilità di grafo 063, mappa 065, tracce 068/129/130, confini e classificazione 131. Fissare identità e writer degli otto byte della voce scratch (+302 puntatore, +314 fase, +316 word rispetto alla base 068). Verificare esattamente il confronto della coppia terminale 131 con il dispatcher 129, distinguendo codice analogo da identità di indirizzo e ruolo. Preregistrare prima della ricerca la relazione attesa tra cursore, fetch del puntatore e A3 all'ingresso del candidato; controllare esplicitamente le basi degli offset (cella puntatore vs A3 dopo il fetch), senza affidarsi alla tabella riassuntiva se ambigua.
2. Partire dalla nuova struttura concatenata 131 e dai writer della struttura voce, non da scansioni generiche degli interrupt. Cercare una catena di nodi della voce inizializzati da writer nativi già ancorati che consegni il cursore al fetch Shape; usare gli accessi e gli archi risolti del grafo esistente. Confrontare il dispatch del flusso compilato usato per inizializzare la voce con un eventuale dispatch del flusso della voce: non confonderli. Una corrispondenza di opcode o offset da sola non è un candidato. Limitare a due catene candidate, ordinate per origine indipendente del cursore, writer e target risolti, poi indirizzo crescente. Massimo 120 istruzioni statiche complessive e due chiamanti risolti. Se nessuna catena dimostra radice, fetch esatto e provenienza A3, STOP; non inventare registri, SRAM, risposte ASIC o chiamate.
3. Controlli statici: origine errata con lo stesso puntatore, A3 traslato di due byte, confondere il callback compilato con il puntatore Shape. Documentare separatamente identità del nodo, accesso e trasferimento; le previsioni statiche non sono osservazioni runtime.

## Handoff coordinatore C-PC1X-070 — predizioni verificabili, non osservazioni

Fonte: [audit indipendente e limiti](../coordinator-results/C-PC1X-070/REPORT.md), [manifest](../coordinator-results/C-PC1X-070/manifest.json), commit report c6066446d8a57a841d322c87ef174eff4dea6400. Sette controlli aritmetici sui metadati superati; nessun replay indipendente. Usare come oracolo geometrico preliminare e verificare contro le istruzioni reali prima di assumere gli operandi.

Sia V la base della **medesima** voce scratch ancorata in 068/129. Il fetch lungo del puntatore Shape dovrebbe leggere V+302…305; all'ingresso del candidato A3 dovrebbe essere V+306 (condizione da provare, non registro da impostare artificialmente).

| Accesso ipotizzato | Offset da V (decimali) | Offset da A3 all'ingresso | Larghezza |
|---|---:|---:|---:|
| Lettura intermedia | 306 | 0 | 4 |
| Lettura intermedia | 310 | 4 | 2 |
| Lettura intermedia | 312 | 6 | 2 |
| Lettura/scrittura fase | 314 | 8 | 2 |
| Scrittura valore | 316 | 10 | 2 |
| Fetch terminale successivo | 318 | 12 | 4 |

Gli offset da A3 sono normalizzati rispetto al suo valore **all'ingresso**, non necessariamente rispetto al registro al momento dell'istruzione: seguire postincrementi e variazioni del cursore. Gli otto byte V+306…313 e i quattro byte V+318…321 non sono dimostrati inizializzati dalle due copie 129. Non attribuire loro tipo, valore o writer senza prova; fermarsi prima di accessi con provenienza ignota. Per Shape 0, la predizione statica è nessuna scrittura a fase/valore e fetch terminale a V+318; per 20/21, le due scritture word previste sono V+314 e V+316. Non dedurre valore numerico runtime dal valore iniziale del compilatore.

Estendere i controlli negativi del gate A agli shift del cursore ±2 e ±4 e alla larghezza errata (long al posto della word). Gli shift devono fallire la corrispondenza delle celle, ma un test aritmetico positivo non sostituisce la prova del writer. Registrare per ogni evento base voce, A3 prima/dopo, indirizzo effettivo, larghezza, writer e origine del target nel grafo locale; riportare nel manifest solo aggregati autorizzati. Se le istruzioni reali contraddicono la geometria, documentare la contraddizione senza adattare retroattivamente la predizione. Non ampliare i budget, cambiare i gate o anticipare la periodicità.

## Gate B — solo dopo un dispatch ancorato
4. Preregistrare prima dell'esecuzione indirizzo e larghezza delle letture e delle scritture previste nelle code 20/21, identità dei writer, operandi conosciuti, confine terminale e destinazione del prossimo fetch. Controllare ogni base e la provenienza dell'eventuale puntatore intermedio e della lettura indicizzata; se ignoti fermarsi prima dell'accesso. Non impostare artificialmente PC all'inizio della coda Shape per sostenere un claim nativo. Il trasferimento deve provenire dalla catena del gate A.
5. Se raggiungibile, usare baseline Solar Lead 20/0, variante Shape 21/0, Phase 20/1 e controllo Min Rate con predizione specifica sulle celle realmente lette. Riscontro Piano & Strings 0/0 e 20/1 solo con stessa origine verificabile. Massimo sette condizioni incluse eventuali sintetiche, 80 istruzioni aggiuntive per condizione e una chiamata ulteriore nota. Fermarsi alla prima scrittura discriminante o al fetch terminale; controllo stesso valore/writer diverso se applicabile. Non inferire tempi o periodicità dal solo singolo aggiornamento.
6. GO circoscritto richiede dispatch effettivo con origine della voce e A3 verificabili, almeno un accesso discriminante e controllo negativo. Se manca un ingresso nativo, risultato NO-GO con singolo prerequisito discriminante e sospensione del percorso; non estendere il budget. Un eventuale risultato strutturale indipendente va riportato come parziale, non come prova di esecuzione. Nessuna prova OS1.01, forma sonora o Hz per inferenza.

Consegna REPORT.md, manifest.json, preregistration.md e grafo aggregato in coordination/results/PC1X-132. Dati grezzi, indirizzi e trace local_only. Nessun dispositivo, MIDI, firmware modificato, serializer, Android o promozione allowlist. Gate unico dopo commit sorgente: python tools/run_task_checks.py --base <SHA-inizio-task>. Stato submitted per review.
