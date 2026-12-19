# PC1X-163 — Confronto integrale OS 1.01 e 2.02

**I 128 record Primary sono byte-identici tra le due immagini ufficiali confrontate.** Nella famiglia di risorse 133, 353 dei 355 ID comuni hanno record identici. Due record, ID 241 e 242, differiscono complessivamente per tre byte, con lunghezza invariata.

| Insieme | Record confrontati | Identici | Diversi | Lunghezza diversa |
|---|---:|---:|---:|---:|
| Program Primary | 128 | 128 | 0 | 0 |
| Famiglia 133, ID comuni | 355 | 353 | 2 | 0 |

Il confronto include intestazione e contenuto integralmente, senza normalizzazione. I due record differenti hanno lunghezza 3.122 e 692 byte. Le differenze rispetto all'inizio dei rispettivi record sono all'offset 21 per ID 241 e agli offset 23 e 330 per ID 242. I valori raw e i diff rimangono nel dettaglio locale. Tra i 128 Primary, il Program **Tripkit/Trashkit**, in posizione Primary 1-based **118** e con `program_id` **43126** (`0xA876`), fa riferimento alla risorsa **ID 241** tramite il campo `keymap_id_candidate` del **layer 2**. Questo identifica una possibile priorità di studio: il record Program identico può rimandare a una risorsa diversa tra le due immagini. Il significato dei tre byte e l'effetto sul suono restano ignoti.

I due record esclusivi 2.02 sono delimitati e misurano 564 e 160 byte. Il 160 non aveva rilevato riferimenti principali o secondari dai 128 Primary esaminati. Nessun timbro è stato attribuito a questi record.

## Controlli

Solar Lead e Piano & Strings, già usati nel 153, e Warm Grand come holdout factory fissato prima del confronto hanno tutti record integralmente identici tra immagini. Per ciascuno, lo scambio con un altro Program e il confronto con un confine spostato di un byte sono respinti. Invertire l'ordine dei layer è discriminante e respinto in tutti e tre. Per i due record risorsa differenti, scambiare ID o spostare il confine viene respinto. ID duplicati nella directory causano un errore, senza essere conteggiati come corrispondenze.

| Evidenza | Trasferibilità supportata |
|---|---|
| Geometria e byte dei 128 Primary | Identici nelle due immagini ufficiali esaminate |
| Record di risorsa 133 | Identici per 353 ID; 241 e 242 richiedono analisi separata |
| Runtime, audio, campione selezionato e scrivibilità | Non determinati dal confronto statico |
| Firmware effettivamente installato sullo strumento | Non attestato dagli archivi |

Il verificatore locale PC1X-163-audit.py controlla i pin SHA-256, usa i parser 160, confronta record completi, verifica i controlli e scrive i diff dettagliati fuori Git. Le immagini restano locali.

## Verifica della correzione

- Sorgente testata: `83743ebb9773601ac61ce5a393a9f2b88e51dda1`, che integra `origin/main` `1d4e355aa12de1dc2f8983bd8c7ffe0c6c304034`; base inizio task: `63f41639baa6b84db51acd247b092601a2220b0a`.
- Riesecuzione di `PC1X-163-audit.py` con l'ambiente PC1X-062 e `PYTHONPATH` fissato alla radice del repository: **PASS**. Ha riprodotto 128/128 Primary identici, 353/355 risorse comuni identiche e il riferimento non ambiguo a Tripkit/Trashkit.
- `python coordination/coordinator-results/C-PC1X-079/verify_review.py`: **PASS**. Riferimento atteso e riportato coincidenti; controllo puntuale di hash e dimensioni degli artefatti del manifest: **PASS**.
- `python tools/run_task_checks.py --base 63f41639baa6b84db51acd247b092601a2220b0a` sul sorgente testato: **PASS 12/12**; 501 test Python raccolti, 499 passati e 2 saltati. Passo Android **PASS** con `:app:testDebugUnitTest`, `:app:assembleDebug` e `:app:assembleDebugAndroidTest`. Log: `%LOCALAPPDATA%/Temp/pc1x-checks-gu_3sgl6`.

Lo skip Android non è stato applicato perché il diff include `manifest.json`; la build è stata realmente eseguita. `assembleDebugAndroidTest` è soltanto compilazione del test APK, non esecuzione strumentale.

## Limiti

Nessuna inferenza su runtime, audio, campione selezionato, scrivibilità o firmware installato; zero autorizzazioni di editing e allowlist invariata. Non sono stati eseguiti replay, disassembly, scansioni fuori record, hardware, MIDI, export, installazione, emulatore o prove fisiche. CI non verificata. Immagini, record e diff raw restano `local_only` e non sono pubblicati.
