# PC1X-179 — Esportazione JSON esplicita di osservazioni raw read-only

Owner PC1X Next · Priorità 1. Baseline `a0a762b17a1fb308da79916c144e5d571c6bc37a` (merge di `origin/main`); branch `codex/pc1x-179-readonly-raw-json-snapshot`. Dipendenze PC1X-038 e PC1X-177 accepted. PC1X-038 già fornisce import/export di proposte e metadati del registry; questa attività aggiunge solo un formato machine-readable, azionato esplicitamente dall’utente, per i byte candidati già proiettati nell’UI.

## Obiettivo e perimetro

Permettere all’utente di copiare o salvare separatamente uno snapshot JSON di un frame importato localmente, contenente i byte osservati alle coordinate candidate del catalogo. Serve a trasferire manualmente osservazioni già disponibili in UI; **non** dimostra semantica, valore del parametro, OS, identità Program, compatibilità, dominio o scrivibilità e non riduce i blocchi di editing.

- Riutilizzare `ResearchProgramCodec`, `OfflineEditSession.candidateRawBytes`, il catalogo esistente e la verifica checksum. Nessun parser parallelo, nuova scansione, nuova acquisizione o input proprietario nel repository.
- Aggiungere schema versionato e generatore read-only: ID, categoria, offset/larghezza candidati, layer, offset body e byte esadecimali osservati. Dichiarare esplicitamente interpretazione, unità, dominio, OS, modello e identità come `UNKNOWN`; usare `candidate_read_only`, non un campo `current_value`.
- Mantenere invariati export/copia del registry metadata-only. Il nuovo export raw deve essere una scelta distinta, chiaramente etichettata come contenente byte candidati; nessun export automatico, condivisione/cloud, trasmissione o serializzazione di un frame.
- Rifiutare frame non validi, coordinate/larghezze incoerenti e output oltre 64 KiB. Non includere campi fuori catalogo; non alterare né conservare mutabilmente il frame originale.

## Test e accettazione

Usare esclusivamente i vettori sintetici già presenti. Verificare JSON conforme al nuovo schema, hash e checksum, tutti i 56 candidati per i layer disponibili, byte/offset precisi, assenza di valori semantici o permessi, layer assente, checksum corrotto, coordinate incoerenti, limite dimensione e immutabilità dell’input. Verificare inoltre che il normale export registry resti metadata-only e che l’UI richieda un’azione esplicita per copia/salvataggio raw.

Nessun Program/dump reale, screenshot sensibile, device, emulatore, installazione, MIDI/SysEx o modifica. Deliverable: implementazione e test Android, schema, `coordination/results/PC1X-179/{REPORT.md,manifest.json}`; gate unico `python tools/run_task_checks.py --base a0a762b17a1fb308da79916c144e5d571c6bc37a`, indicando esiti, skip e limiti. Self-review non indipendente.
