# PC1X-061 — Ricostruzione semantica statica

## Riesame del 25 novembre 2026

**Abbiamo localizzato il banco Primary nell'aggiornamento PC1 v2.02.** Per Solar Lead e Piano & Strings, tutti e quattro i gruppi DSP di 48 byte coincidono integralmente, nello stesso ordine, con i rispettivi dump Program PC1X archiviati. Il primo audit aveva cercato le firme in sei rappresentazioni tutte costruite a partire dallo stesso confine errato. Il suo risultato negativo è riproducibile solo entro quel perimetro.

| Prova offline | Risultato sul file ufficiale |
|---|---|
| Framing dei 31 blocchi distinti | Decodificando MSB-first dal byte zero-based 10 del frame fino a prima di F7, ciascun blocco contiene 65.544 byte e quattro bit finali a zero. La ricodifica riproduce esattamente il campo impacchettato in 31 casi su 31. I primi quattro byte, big-endian, avanzano da 65.536 con passo 65.536. Prendendo i successivi 65.536 byte si ricostruisce il contenuto sotto esame. Il significato degli ultimi quattro byte è ancora aperto. |
| Controllo sulla fase dei bit | La fase scelta recupera 86/86 finestre Solar Lead e i due nomi univoci. Le altre sette fasi, confrontate su immagini della stessa dimensione, restituiscono zero finestre e zero nomi. Le finestre sono sovrapposte. La conta descrive la copertura, senza attribuire indipendenza statistica a 86 osservazioni. |
| Confini dei Program | Da Stereo Grand, la lunghezza big-endian nell'intestazione di ogni record porta all'intestazione successiva. I 128 record hanno identificativi consecutivi e nomi distinti e terminati. L'ultimo passo arriva all'intestazione della serie seguente. |
| Solar Lead | Nel suo record delimitato dalla lunghezza, quattro gruppi DSP non sovrapposti su quattro sono identici ai gruppi del dump, nell'ordine dei layer. Ognuno comprende i byte relativi 182–229 inclusi del layer nel dump. |
| Piano & Strings | Stessa verifica su un secondo Program e una cattura differente. Quattro gruppi su quattro corrispondono. Scambiando le catture fra i due Program, zero gruppi nella posizione corrispondente in entrambe le direzioni. Nessuna delle 23 permutazioni alternative dei quattro layer per Program riproduce l'intera sequenza. |
| Controllo preliminare CPU32 | Con il nuovo allineamento, dei 55 possibili salti o chiamate assolute, 52 hanno una destinazione pari nell'immagine secondo l'indirizzamento candidato. Otto puntano a una parola compatibile con un prologo. Questo controllo non identifica il lettore dei Program. |

**Implicazione per l'editor.** I descrittori che contengono Filter Coarse e le profondità di modulazione hanno ora una corrispondenza diretta fra due preset del pacchetto 2.02 e due catture precedenti. La posizione dei gruppi nel record di fabbrica varia. Il passo di 232 byte rimane un riferimento per il dump espanso. Per attribuire al motore una formula in cent o in note serve ancora seguire la lettura del campo fino alla sua conversione. Nessun nuovo parametro è stato abilitato in scrittura.

Il [riepilogo numerico](alignment-summary.json) identifica i tre ingressi tramite SHA-256. Il [verificatore](../../../tools/pc1x_discovery/preset_alignment.py) genera solo metadati. L'immagine e i record vengono confrontati in memoria. Esecuzione dal worktree di ricerca:

```sh
python -m tools.pc1x_discovery.preset_alignment PC1X_COMB202.zip solar-baseline.syx piano-baseline.syx
python -m unittest tests.test_pc1x_preset_alignment tests.test_pc1x_firmware_evidence tests.test_pc1x_discovery tests.test_pc1x_semantic tests.test_triage_firmware tests.test_analyze_firmware -q
python -m unittest discover -s tests -q
```

44/44 test mirati superati. Suite completa 332/333, con lo stesso errore preesistente sulle dipendenze fra code documentato sotto. Il prossimo riscontro utile è una traccia statica dalla lettura di un descrittore di uno dei due record alla trasformazione di Filter Coarse. L'identità dei descrittori fornisce un punto di partenza verificato.

## Primo audit, prima della correzione del framing

**Esito:** zero nuovi campi dell'atlante e zero relazioni semantiche corroborate dal firmware. Due ipotesi operative hanno dato esito negativo nel perimetro misurato. La ricerca ha usato il firmware ufficiale PC1 v2.02 e una cattura Program PC1X OS 1.01 già conservata. [Fonte del pacchetto](https://kurzweil.com/pc1x/#downloads)

## Fonti e perimetro

| Fonte | Uso nell'audit |
|---|---|
| Archivio Kurzweil 2.02 | SHA-256 coincidente con l'inventario storico. Il parser esistente ricostruisce 37 messaggi logici, inclusi 35 blocchi dati di cui 31 distinti. L'archivio combina OS e oggetti preset secondo il README del produttore. |
| PC1X OS 1.01 | Il dump Solar Lead è un riferimento per la struttura del Program. Il firmware eseguibile di questa versione non è stato trovato nelle fonti locali esaminate. |
| PC2 Manager 1.1 | PC1X-060 descrive valori visualizzati per Filter Coarse e due scale di modulazione del filtro. È una fonte di ipotesi. La pipeline esclude queste osservazioni dalla validazione di un codec firmware della PC1X. |
| Architettura | La scheda hardware del progetto identifica MC68331/CPU32. I blocchi candidati non hanno ancora prodotto un'area di codice con indirizzamento convalidato. Questo audit usa Python 3.12, il parser di trasporto esistente e un controllo statico delimitato dei riferimenti CPU32. Capstone non è installato nell'interprete principale e non è stato necessario per questo controllo. |

Baseline di ricerca PC1X-060 puntata a `e230c15` come indicato dalla scheda. La semantica dei tre campi prioritari non è stata trasferita tra versioni o tra PC2 e PC1X.

## Prove e risultati

1. **Presenza diretta, nella forma già nota, di frammenti di layer del Program 1.01.** Le sei interpretazioni preesistenti del trasporto sono due flussi a 7 bit e quattro combinazioni di maschera. Su ciascuna immagine candidata sono state cercate 86 finestre distinte di 16 byte del riferimento che superano un filtro di varietà e contenuto. Nessuna corrispondenza esatta nelle 516 combinazioni. Lo stesso ordine dei tre marcatori DSP compare in tutti i quattro layer del riferimento. Nelle immagini candidate non compare neppure una volta. Una permutazione di controllo produce due occorrenze isolate, senza ripetizione a distanza di un layer.
2. **Mappa lineare candidata per salti e chiamate assolute CPU32.** Nelle sei rappresentazioni, 25 parole allineate hanno una forma compatibile con salti o chiamate assolute. Zero destinazioni cadono nell'immagine agli indirizzi e allineamenti previsti dalla mappa lineare scelta, basata sulla precedente ipotesi di un blocco iniziale escluso. Un opcode apparente non è una catena di riferimenti. Il controllo non copre salti relativi, chiamate indirette, immagini sparse o indirizzi rilocati.

I due esiti respingono l'uso diretto di queste rappresentazioni per identificare quel Program e una routine verificata nel modello di indirizzamento esaminato. Rimangono possibili versioni diverse degli oggetti, trasformazioni del contenitore, altre mappe e altre forme di dispatch. Il test non determina quale alternativa valga.

**Filter Coarse, Filter Source 1 Depth e Filter Max Depth:** nessun collegamento verificato da un lettore Program a una routine di interpretazione. Restano aperti signedness, bias, soglie e limiti sul firmware. **DSP, keymap, envelope, LFO, modulazione, amplificazione ed FX:** senza un oggetto o una routine attribuibile, non sono stati aggiunti candidati a Program-common o layer. L'output di prova contiene conteggi e hash. I file originali e le annotazioni locali restano fuori da Git.

## Riproduzione

```sh
python -m tools.pc1x_discovery.firmware probe path/to/PC1X_COMB202.zip path/to/recorded-solar-lead.syx
python -m tools.pc1x_discovery.firmware validate path/to/trace-bundle.json path/to/image.bin path/outside/git/evidence.json
python -m unittest tests.test_pc1x_firmware_evidence tests.test_pc1x_discovery tests.test_pc1x_semantic tests.test_triage_firmware tests.test_analyze_firmware -q
python -m unittest discover -s tests -q
```

Il probe verifica gli hash di entrambe le fonti. Il validatore legge tracce statiche normalizzate da chi analizza il codice e verifica versione, hash, intervalli di codice già identificati e quattro siti del percorso entrata → lettura → trasformazione → destinazione. Applica le operazioni annotate ai valori di osservazioni separate del medesimo contesto. Richiede due gruppi indipendenti e due codici distinti per indicare supporto. Separazione delle fonti, conteggio di contraddizioni e confronto di interpretazioni concorrenti sono verificati con fixture originali. Il validatore non ricava da solo il flusso di controllo da un elenco di indirizzi. `--public-summary` emette esclusivamente conteggi.

**Verifiche:** 40 test mirati superati. Nella suite generale passano 328 test su 329. L'unico fallimento è la verifica preesistente delle dipendenze della coda, `test_coordination_queue.CoordinationQueueTests.test_queue_valid_and_task_files_exist`. I dati locali sono conservati sotto `%LOCALAPPDATA%/Pc1xResearch/PC1X-061`.

## Due verifiche successive, entrambe offline

1. Verificare una nuova ipotesi sul contenitore cercando due oggetti distinti con confini coerenti e confrontando le firme con controlli permutati. Due attribuzioni coerenti renderebbero verificabile il legame con il payload di preset. Un risultato limitato a stringhe isolate o coincidenze nei controlli non lo sostiene. Fermarsi dopo il confronto con i controlli.
2. Una volta verificato un intervallo di codice e un indirizzamento, seguire un accesso alla posizione candidata Filter Coarse fino alla trasformazione del valore. Annotare anche una seconda interpretazione plausibile e verificarle contro valori visualizzati o misurati indipendentemente sulla stessa versione. Fermarsi se manca un salto risolto, una lettura attribuibile o un confronto compatibile.
