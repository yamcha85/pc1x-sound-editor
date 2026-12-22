# PC1X-180 — Proiezione read-only di rapporti PC1X nel catalogo parametri Android

Owner PC1X Next · Priorità 1. Baseline `102638a83b2abf28d1b4d9c28e8a613dc4e318d8`; branch `codex/pc1x-180-os101-catalog-report-bridge`. Dipendenze PC1X-164, PC1X-165 e PC1X-177 accepted. Contesto scelto dall’utente: rapporti factory OS 1.01 PC1X-164 di Solar Lead, Piano & Strings e Warm Grand; sono derivati da immagine firmware pinned, **non** readback hardware.

## Risultato funzionale

Collegare al pannello del catalogo, come riferimento read-only separato, i valori raw presenti nell’`SoundInspectionReport` già importato. Lo scopo è rendere ricercabili gli stessi ID stabili nel catalogo e nel rapporto Program/layer, senza duplicare parser o presentare un report come stato corrente dello strumento.

- Riutilizzare `SoundInspectionDecoder`, `SoundInspectionReport`, `SoundInspectionField` e `ParameterCatalog`; proiettare solo ID esattamente uguali e larghezza coerente. Vietati mapping per etichetta, offset alternativo o analogia PC2.
- Passare il report importato dalla schermata principale al pannello parametri. Mostrare per Program/layer: nome e contesto dichiarati, formato, hash sorgente/provenienza, valore esclusivamente raw oppure ragione UNKNOWN. Etichettare ogni dato come proveniente dal rapporto e non dal frame importato né da una lettura live.
- Per questi profili firmware-derived, mantenere PC1X OS 1.01 come contesto del report, non come versione verificata sul dispositivo. Algoritmo, blocco DSP, interpretazione sonora, dominio, unità e capability restano UNKNOWN salvo evidenza esplicita già nel rapporto.
- Preservare il breadcrumb `ALGORITHM UNKNOWN` / `BLOCK UNKNOWN`, filtri e flusso esistente. Nessun esempio `synthetic.*` nella UI reale, nuovi slider, valori typed inventati, writer, export installabile o TX.

## Test e accettazione circoscritta

Test JVM dell’adapter per mapping ID/width esatti, dato raw, UNKNOWN, layer assente, campo non incluso nella versione del rapporto, mismatch di width, report con Program A/B e assenza di fallback. Aggiungere una verifica local-only facoltativa dei tre rapporti PC1X-164 fissati dagli hash del manifest: 3 Program, 11 layer totali e campi LFO/FUN raw. Il test locale legge i file dalla directory indicata da `PC1X_LOCAL_REPORT_DIR`, verifica gli hash attesi e non stampa né committa i rapporti; in assenza del corpus deve dichiarare esplicitamente SKIP. Fixture Git soltanto sintetiche.

Eseguire `python tools/run_task_checks.py --base 102638a83b2abf28d1b4d9c28e8a613dc4e318d8`; build APK, test JVM e compilazione AndroidTest obbligatori. Nessuna installazione o esecuzione Compose automatica, prova hardware, acquisizione, MIDI/SysEx o uso di nuovi dump. Deliverable `coordination/results/PC1X-180/{REPORT.md,manifest.json}`. Non chiude PC1X-054: il parser del contratto C-PC1X-060, la navigazione semantica completa e la verifica UI runtime restano da valutare separatamente.
