# PC1X-183 — Preview locale bloccata di ricette `research_only`

Il pannello JSON Android ora offre una preview separata per ricette v0.1. La validazione usa parser JSON stretto, limiti di dimensione/nidificazione e controlli dei campi previsti da `schemas/sound-recipe-schema.json`; è accettato soltanto `installability: research_only`. `candidate_unverified` e `validated_program_sysex` sono rifiutati, non degradati.

La preview elenca i valori come dichiarazioni dell’input. Un ID presente nel catalogo è indicato soltanto come corrispondenza a un candidato read-only e mostra la nota `missing_proof` già registrata; un ID sconosciuto resta visibile e unmapped senza prova inventata. `canApply` è sempre `false`. La schermata avverte che OS, valori, evidenze e metadati non sono verificati e che non viene prodotto alcun diff.

La patch `dry_run` conserva un’azione UI distinta. Non sono stati modificati catalogo, allowlist, `OfflineEditSession`, codec o writer. Il brief PC1X-149 non è una recipe JSON; i test usano quindi fixture sintetiche conformi allo schema, senza leggere artefatti locali privati.

## Verifica

- `python tools/run_task_checks.py --base c0c38396303472b1df82d66bfb5154bfb966cd89`: **PASS 12/12**, full scope, sul gate HEAD `7053a49efe2c57447813b1b69ec763354de1b762`, working tree pulito.
- Suite Python: `tests=554`, `skipped=2`; compilazione e controlli catalogo/dipendenze: PASS.
- Android: `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest`: PASS. APK strumentale compilato; nessun emulatore o tablet eseguito. I test JVM includono i casi positivi/negativi di `SoundRecipePreviewTest`.

Self-review accettata, non indipendente. Nessuna recipe reale è stata importata. Nessun Program è stato modificato o confrontato; nessun diff semantico/raw, export installabile, MIDI/SysEx, installazione o prova hardware. Branch locale non pubblicato e stato PR non verificato.

## Ostacolo residuo

Per produrre un diff o abilitare editing restano da dimostrare codec, semantica, valore corrente e scrivibilità nello specifico contesto Program/algoritmo/OS. PC1X-054 resta blocked; questo incremento non promuove alcun campo.
