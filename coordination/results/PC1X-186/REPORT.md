# PC1X-186 — Rapporto JSON di preflight ricetta

**Esito: accettato in self-review, non indipendente.** La preview locale v0.1/v0.2 può salvare, solo su richiesta, un rapporto JSON diagnostico. L’export distingue input invalido da ricetta di ricerca valida ma bloccata e riporta stato binding, claim di evidenza, ID/stati catalogo, layer osservati e prove mancanti.

Il formato chiuso `schemas/sound-recipe-preflight-report-v0.1.json` fissa `can_apply=false`, `diff_status=not_performed` e `raw_bytes_included=false`. Non esporta valori ricetta, nome, hash esatti, offset o byte; non produce un piano di modifica. Un binding coincidente resta limitato all’identità dei byte, non a Program, OS o semantica. La UI usa il selettore file Android avviato esplicitamente dall’utente.

## Verifiche

- Test schema Draft 2020-12: **5/5 PASS**, istanze sintetiche valide e negative.
- `SoundRecipePreviewTest`: **17/17 PASS** su fixture sintetiche, inclusi v0.1/v0.2, binding/mismatch, input invalido, righe ignote e assenza di valori/hash/raw/offset nell’output.
- Gate completo `python tools/run_task_checks.py --base b906db811e1d134e01143e7a3647185c11887e06`: **PASS 12/12**, full scope, `HEAD=75afacc57eeeeb045113d003560f16af351de912`, working tree pulito. Python: **564 test, 2 skip**. Android: PASS per `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest`. `ANDROID_HOME` impostato solo nel processo di gate; nessun `local.properties` aggiunto. Log: `%LOCALAPPDATA%/Temp/pc1x-checks-enxzehp5`.
- Dopo consegna report e aggiornamento coda, gate metadata-only su `35a1f175a260cf2940f049fa2363a96836868f68`: **PASS 3/3** (JSON, coordination queue 3/3, coordinator queue 4/4); full suite e Android **NOT RUN** in questo gate focused. Log: `%LOCALAPPDATA%/Temp/pc1x-checks-8zbrifth`.
- Nessuna CI, UI runtime su emulatore/tablet, installazione, Program reale, dispositivo, MIDI/SysEx o prova fisica.

Non cambiano catalogo, allowlist, codec o writer. Nessun campo è promosso; semantica, dominio, compatibilità, scrivibilità e diff restano UNKNOWN/non eseguiti. La funzione è un feedback JSON per ricerca esterna, non editing.
