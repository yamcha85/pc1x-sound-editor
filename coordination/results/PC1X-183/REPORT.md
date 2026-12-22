# PC1X-183 — Preview locale bloccata di ricette `research_only`

Il pannello JSON Android ora offre una preview separata per ricette v0.1. La validazione usa parser JSON stretto, limiti di dimensione/nidificazione e controlli dei campi previsti da `schemas/sound-recipe-schema.json`; è accettato soltanto `installability: research_only`. `candidate_unverified` e `validated_program_sysex` sono rifiutati, non degradati.

La preview elenca i valori come dichiarazioni dell’input. Un ID presente nel catalogo è indicato soltanto come corrispondenza a un candidato read-only e mostra la nota `missing_proof` già registrata; un ID sconosciuto resta visibile e unmapped senza prova inventata. `canApply` è sempre `false`. La schermata avverte che OS, valori, evidenze e metadati non sono verificati e che non viene prodotto alcun diff.

La patch `dry_run` conserva un’azione UI distinta. Non sono stati modificati catalogo, allowlist, `OfflineEditSession`, codec o writer. Il brief PC1X-149 non è una recipe JSON; i test usano quindi fixture sintetiche conformi allo schema, senza leggere artefatti locali privati.

## Verifica

L'ultimo incremento mostra anche il `missing_proof` già presente nel catalogo per gli ID riconosciuti. È stato aggiunto dopo il gate sul commit `71faeb68f570047b06a809f798a0f6b2adf055c5`; il gate completo sul codice aggiornato è in corso e il suo risultato va registrato prima dell'accettazione.

Nessuna recipe reale è stata importata. Nessun Program è stato modificato o confrontato; nessun diff semantico/raw, export installabile, MIDI/SysEx, installazione o prova hardware. La review finale e lo stato di accettazione restano in attesa del gate aggiornato; branch locale non pubblicato e stato PR non verificato.

## Ostacolo residuo

Per produrre un diff o abilitare editing restano da dimostrare codec, semantica, valore corrente e scrivibilità nello specifico contesto Program/algoritmo/OS. PC1X-054 resta blocked; questo incremento non promuove alcun campo.
