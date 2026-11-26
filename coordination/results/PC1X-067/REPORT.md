# PC1X-067 — Consolidamento delle evidenze per l’editor

I replay offline sull’immagine OS 2.02 hanno ritrovato **128 Program Primary e 416 finestre DSP**, **55 tabelle di salto con 612 celle** e **1.760 oggetti, di cui 521 Program**, nelle finestre Flash previste. Il catalogo di ricerca collega 17 ID esistenti ai relativi byte nei descrittori Primary. Restano aperte la lettura del candidato Filter Coarse da parte di un consumatore, la sua conversione, le unità e il dominio.

| Task | Commit sorgente | Esito del replay e integrazione |
| --- | --- | --- |
| [PC1X-060](../PC1X-060/REPORT.md) | `e4aafefbd2465f27cd2d4fab9a5b1da87158f356` | Recuperati audit storico e follow-up finale PC2, assente dalla catena di PC1X-064. Il follow-up riproduce 28 coppie isolate, 12/12 riflessioni e due casi `fit_only` in un singolo contesto PC2 Manager 1.1. |
| [PC1X-061](../PC1X-061/REPORT.md) | `f058b3ddf85e9aefd8cce18095ed58308c9b6d39` | Riprodotti probe e 31 roundtrip di trasporto. Le 86 finestre del controllo sulla fase si sovrappongono. Le otto corrispondenze esatte in due preset ancorano la struttura locale fra catture e ROM. |
| [PC1X-062](../PC1X-062/REPORT.md) | `229d658c070ec55a5d6dc8a40bb749bf8f9bbe1a` | Riprodotti 128 record, 416 finestre e la partizione 2/101/25 Program. Le 35 posizioni variabili esaminate producono zero candidati con il criterio statistico fissato. |
| [PC1X-063](../PC1X-063/REPORT.md) | `93d0e79a5bde2353a41406fd99541edbabefedcb` | Riprodotti audit e due follow-up. Le 55 tabelle con 612 celle derivano dal grafo, mentre PC1X-061 contava 55 possibili opcode assoluti. Le 55.670 istruzioni raggiunte delimitano la mappa ricostruita. Restano 822 trasferimenti irrisolti. |
| [PC1X-064](../PC1X-064/REPORT.md) | `2b6e8f463b8a540b2a81e7897550ebb9d5097027` | Riprodotti directory, lookup e lettura iniziale del gestore nativo su tre origini ROM, una riservata. Scanner e predittore posizionale ritrovano tutte le 416 finestre, comprese 79 in 25 Program riservati. Lo scanner attraversa 5.994 blocchi fino ai 128 terminatori. |
| [PC1X-065](../PC1X-065/REPORT.md) | `2f6c8d5e547b748f023ebf7c8a308efa8faddd05` | Riprodotta la verifica degli indirizzi per 1.760 oggetti e 521 Program, inclusi 128 Primary. Il modello distingue Flash, tabella di dispatch SRAM e finestre ASIC. La configurazione della scheda è quella compatibile con l’immagine esaminata. |

## Correzioni di revisione

- Il replay delle profondità PC2 convalida tutti i percorsi del ledger, inclusi baseline, ripristini e screenshot, prima di creare lo scratch. Rifiuta percorsi assoluti, uscite dalla directory, symlink e ID duplicati. Gli output sono esclusivi e le fonti restano in sola lettura. Un conflitto di etichetta a parità di campo e codice arresta il confronto. Il modello conta ogni coppia codice/valore una volta per partizione e riporta a parte i conteggi dei corpi e dei gruppi. Resta attivo il controllo di sovrapposizione fit/holdout. [Review PC1X-060](../../reviews/PC1X-060-code-review-2026-11-26.md)
- Il valutatore firmware esporta `site_evidence`, `observational_fit` e `static_provenance_verified`. Quattro siti in intervalli di codice e una formula compatibile con due osservazioni lasciano la provenienza statica indeterminata. Gli output, inclusi i riepiloghi, richiedono nomi nuovi. Il report con i dettagli richiede una destinazione esterna a Git. [Review PC1X-061/063](../../reviews/PC1X-061-063-code-evidence-review-2026-11-26.md)
- I claim CPU32 sono vincolati a immagine, campo e coppia Program/layer ricostruita. Lo scope di `--claims` ha la forma `{"bank":"Primary","program_number":1,"layer_index":0}`, con numero 1-based e indice 0-based. Un sito di lettura ancorato e archi adiacenti danno al massimo `static_route_only`. I conflitti fra load diversi nello stesso contesto sono espliciti. Un test usa una sovrascrittura di registro tra load e trasformazione per verificare che provenienza e interpretazione restino indeterminate. [Audit CPU32](../../../tools/pc1x_discovery/cpu32_parameter_audit.py)
- Il parser verifica l’hash e apre lo ZIP sullo stesso buffer. L’hash dell’atlante è calcolato sul testo UTF-8 con terminatori di riga normalizzati a LF. Nel riepilogo PC1X-064, `wrong_os_rejected` (128/128) misura un controllo dell’etichetta della versione sugli stessi dati. `wrong_record_rejected` misura l’identità del record e `wrong_record_geometry_rejected` il cambio delle posizioni. I controlli non stabiliscono la compatibilità binaria con OS 1.01. [Review PC1X-062/064](../../reviews/PC1X-062-064-cross-evidence-review-2026-11-26.md)

## Confini del catalogo

I confini dei record Primary derivano dal directory e dalle lunghezze verificate fino al terminatore. Le 17 posizioni del catalogo sono relative al gruppo da 48 byte. Le 28 posizioni già coperte nello screening si riferiscono alla finestra più ampia da 80 byte e includono anche il candidato algoritmo. La posizione del gruppo varia nel record ROM e il passo 232 appartiene al dump espanso. I metodi strutturali condividono immagine, ancore e corpus. I metadati usano gli ID esistenti e il contesto `program.layer_topology`. I valori osservati nel banco restano descrittivi. [Schede di prova](../../../evidence/pc1x-field-proof-cards-v0.1.json) · [Inventario C-PC1X-062](../../coordinator-results/C-PC1X-062/inventory.json)

L’evidenza consolidata riguarda la struttura di fabbrica OS 2.02. Restano a zero i nuovi campi con semantica verificata, le promozioni di accesso sul dispositivo e le nuove autorizzazioni di scrittura. L’allowlist include **0 campi scrivibili su 56**. Il diff preserva PC1X-056/057, il motore e il CLI induriti di PC1X-059, il catalogo impacchettato e i sorgenti Android. PC1X-066 segue il percorso di revisione previsto da PC1X-068.

## Riproduzione

Eseguire dalla radice con Python 3.12.14, Capstone 5.0.7 e jsonschema 4.26.0. `ARCHIVE`, `SOLAR`, `PIANO`, `LEDGER` e `PROVENANCE` indicano gli ingressi locali identificati nel manifest. `WORKSPACE` contiene le cartelle locali `research` e `tmp`. `SCRATCH` è una directory esterna a Git con destinazioni di output nuove. Gli output dettagliati e le fonti originali sono conservati localmente.

```sh
python -m tools.pc1x_discovery.semantic_audit "$WORKSPACE" "$SCRATCH/pc2-historical"
python -m tools.pc1x_discovery.depth_followup "$LEDGER" --local-output "$SCRATCH/pc2-depth-private.json"
python -m tools.pc1x_discovery.firmware probe "$ARCHIVE" "$SOLAR"
python -m tools.pc1x_discovery.preset_alignment "$ARCHIVE" "$SOLAR" "$PIANO"
python -m tools.pc1x_discovery.factory_miner "$ARCHIVE" "$SOLAR" "$PIANO" --local-output "$SCRATCH/factory-private.json"
python -m tools.pc1x_discovery.cpu32_parameter_audit "$ARCHIVE" "$SOLAR" "$PIANO" --local-output "$SCRATCH/cpu32-private.json"
python -m tools.pc1x_discovery.cpu32_followup "$ARCHIVE" "$SOLAR" "$PIANO" --local-output "$SCRATCH/followup-private.json"
python -m tools.pc1x_discovery.cpu32_loader_audit "$ARCHIVE" "$SOLAR" "$PIANO" --local-output "$SCRATCH/loader-private.json"
python -m tools.pc1x_discovery.pc1x_object_provenance "$ARCHIVE" "$SOLAR" "$PIANO" --local-output "$SCRATCH/provenance-private.json"
python -m tools.pc1x_discovery.pc1x_memory_edges "$ARCHIVE" "$PROVENANCE" --local-output "$SCRATCH/memory-private.json"
python -m unittest \
  tests.test_pc1x_semantic tests.test_pc1x_depth_followup tests.test_pc1x_firmware_evidence \
  tests.test_pc1x_preset_alignment tests.test_pc1x_factory_miner tests.test_pc1x_cpu32_audit \
  tests.test_pc1x_cpu32_followup tests.test_pc1x_cpu32_loader tests.test_pc1x_object_provenance \
  tests.test_pc1x_memory_edges tests.test_parameter_discovery_inventory tests.test_pc1x_discovery \
  tests.test_coordination_queue tests.test_coordinator_queue
python -m unittest discover -s tests
python -m compileall -q tools tests
python tools/generate_android_parameter_catalog.py --check
python tools/check_pc1x_promotion_matrix.py
```

I dieci riepiloghi riproducono gli aggregati fissati. Per l’audit storico PC2, il blocco `audit` aggiunto dallo stdout è stato confrontato con il manifest. Sei output dettagliati di PC1X-062–065 coincidono byte per byte con gli archivi locali. I dettagli PC2 riflettono i nuovi contatori e, nell’audit storico, includono percorsi assoluti che dipendono dallo scratch. Sono stati verificati otto manifest originali, cinque definizioni JSON Schema e sette istanze. Gli hash originali dei file corretti si riferiscono ai blob dei commit sorgente. Il manifest di consolidamento identifica gli scostamenti e lo stato testato. [Manifest](manifest.json)

La suite mirata ha superato 120 test su 121 e quella completa 405 su 406, entrambe con zero errori. In entrambe è stato saltato il solo test con creazione di un symlink reale perché Windows ha negato il privilegio. Sono passati i controlli delle due code, la compilazione Python, il confronto del catalogo Android generato e il controllo delle promozioni. Il confronto Git conferma che il catalogo impacchettato e i sorgenti Android coincidono con main.
