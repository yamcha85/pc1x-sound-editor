# C-PC1X-061 — Suite di conformità contratto JSON ↔ catalogo Android (P1, coordinatore)

## Obiettivo
Verificare offline la parità tra identificativi/capability dell'atlante, JSON esterno e asset Android, applicando invarianti C-PC1X-058 e promozione C-PC1X-057.

## Lavoro
Inventariare script/test esistenti prima di aggiungerne; creare test Python o estendere quelli esistenti (non modificare codice Android assegnato a Codex) per duplicati ID, campi sconosciuti, mismatch OS, metadati incomplete, 0 writable, ordine/layer, JSON malformato, valori/range unknown. Generare fixture **sintetiche** e output machine-readable per CI. Non considerare i 56 campi una mappa esaustiva.

## Deliverable
Suite eseguibile con comando riproducibile, risultati reali, REPORT.md e manifest in `coordination/coordinator-results/C-PC1X-061/`; segnalare problemi Android come proposte per Codex senza correggere task in_progress.

## Gate
Fail-closed, zero TX, nessun file proprietario; test effettivamente eseguiti o dichiarati non eseguiti.
