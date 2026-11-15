# PC1X-037 — modello di editor typed e modifica offline solo con capability verificata

**Owner esclusivo PC1X Next / Codex · Priorità 1.** Dipende da PC1X-036 e PC1X-025/026.

## Obiettivo

Preparare l'architettura che potrà modificare **ogni parametro realmente editabile della PC1X** quando sarà validato, invece di sviluppare singoli slider fissi: `ParameterDescriptor` (ID, tipo, enum/range, layer/algoritmo/OS, access), `ProgramSnapshot`, `EditCommand`, `EditSession`, fail-closed validator, preview, diff, undo/redo.

**L'allowlist PC1X attuale è vuota (0/56)**: nessun parametro PC1X reale può essere reso scrivibile o serializzato dal normale percorso. Testare i controlli con **descriptor totalmente sintetici etichettati TEST ONLY** e valori fittizi non scambiabili per Program PC1X. La UI reale per tutti i candidati resta read-only con motivo esplicito. Un parametro si abiliterà solo dopo prova e aggiornamento della allowlist da coordinatore, con range, bit mask, roundtrip e OS compatibili.

## Test/risultati

JVM test su type/range, dipendenze, savepoint, prev/next, conflitti, rollback, cambi layer e rifiuto di privilegi se l'AI o la UI tentano di aggirare la capability. Nessun export `.syx`, nessun MIDI e nessun editor di raw byte arbitrario. Non duplicare la logica già presente in `OfflineEditSession` o nella cronologia locale; riusarla.

Deliverable codice/Kotlin tests/report/manifest; esplicitare quali funzioni sono architettura con fixture e quali modifiche real-device sono ancora bloccate.
