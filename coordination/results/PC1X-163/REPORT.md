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

Il verificatore locale PC1X-163-audit.py controlla i pin SHA-256, usa i parser 160, confronta record completi, verifica i controlli e scrive i diff dettagliati fuori Git. Le immagini restano locali. Non sono stati eseguiti replay, disassembly o prove hardware.
