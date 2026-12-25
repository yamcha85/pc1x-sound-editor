# PC1X-186 — Esportazione JSON dell’esito di preflight ricetta

Owner PC1X Next · Priorità P1. Base/task start `b906db811e1d134e01143e7a3647185c11887e06`; branch `codex/pc1x-186-recipe-preflight-report`.

## Obiettivo e perimetro

Rendere riutilizzabile da un’AI esterna o da un revisore il risultato già prodotto dalla preview locale delle ricette v0.1/v0.2, esportando su richiesta un **rapporto diagnostico machine-readable** con stato di validazione, binding e prove mancanti. Questo colma il passaggio JSON di feedback; non crea un piano di modifica né dimostra che un Program possa essere cambiato.

Fonti da riusare: `SoundRecipePreview.Report`, i test di PC1X-183/185 e l’attuale UI in `ParameterCatalogPanel`. PC1X-184/185 già esportano separatamente osservazioni raw; non duplicarle né unirle al rapporto. Nessuna review indipendente è prerequisito, ma la consegna deve dichiarare self-review.

## Contratto richiesto

1. Aggiungere uno schema versionato autonomo, ad es. `schemas/sound-recipe-preflight-report-v0.1.json`, chiuso con `additionalProperties: false`. Il rapporto deve distinguere:
   - input invalido/non supportato (`invalid_input`, errori di validazione);
   - input sintatticamente valido ma bloccato (`research_only_blocked`);
   - `can_apply: false`, `diff_status: not_performed`, `raw_bytes_included: false` in ogni caso.
2. Per una ricetta valida riportare versione schema input, stato del frame binding, claim `evidence_status` come claim, ID, `layer_index` quando presente, match catalogo/ID ignoto, raw-reference status, layer osservati solo come numeri e i `proofNeeded`/blocchi già dichiarati dal catalogo. Non riportare nome ricetta, valori proposti, hash esatti, offset o byte raw. Un binding hash/count coincidente continua a dimostrare soltanto identità dei byte, non Program, OS, semantica o scrivibilità.
3. Per input invalido non includere righe parametro; riportare solo errori controllati. Tutte le stringhe non fidate devono restare limitate e non comparire come JSON HTML/script.
4. Aggiungere un’azione UI esplicita per salvare il rapporto JSON tramite destinazione scelta dall’utente, disponibile dopo una preview; dichiarare che contiene solo ID/stati/prove mancanti e non raw/value. Limitare l’output a 256 KiB. Nessun export automatico, applicazione, staging, serializer, diff o modifica della sessione.
5. Test JVM v0.1/v0.2: valido, invalido, hash/count mismatch, snapshot assente, layer/ID ignoto e output bloccato. Assert di assenza di valori ricetta, hash, byte, offset e campi extra. Test Draft 2020-12 dello schema con fixture sintetiche positive/negative. La preview esistente e `canApply=false` devono restare invariati.

## Criteri e limiti

Il risultato è accettabile se Android può produrre e salvare soltanto un rapporto conforme allo schema, con stati non ambigui e senza dati raw o valori ricetta; i casi invalidi/blocked non devono diventare applicabili. Non modificare catalogo, allowlist, schemi recipe v0.1/v0.2, `OfflineEditSession`, codec o writer. Nessun dato/Program reale: usare esclusivamente fixture sintetiche versionate.

Gate completo obbligatorio per il cambio applicativo: `python tools/run_task_checks.py --base b906db811e1d134e01143e7a3647185c11887e06`; aggiungere il test mirato di schema e `:app:testDebugUnitTest` se non già coperti dal gate. Registrare SHA, output effettivo, skip e limiti.

Vietati diff semantici/raw, staging/apply, payload installabile, export Program, MIDI/SysEx, installazione, emulator/runtime, dispositivo e prove fisiche. Nessun claim di semantica, dominio, compatibilità o scrivibilità; PC1X-054 resta blocked e PC1X-098/099/070 sospesi/bloccati.

Deliverable: task/report/manifest/queue aggiornati; report `coordination/results/PC1X-186/REPORT.md`, manifest e self-review in `coordination/reviews/PC1X-186.md`.
