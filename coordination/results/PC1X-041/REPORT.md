# PC1X-041 — gate regressioni e QA PR Android #1

Data: 2026-11-21

Branch: `codex/pc1x-android-integrated-review`

PR: [#1](https://github.com/yamcha85/kurzweil-pc1x-research/pull/1) (draft; nessun merge)

Base sincronizzata prima delle modifiche: `8f38e3fba71b5d01de0df9a795a2857203941364`.

## Correzioni alle regressioni Python

1. `tests/test_coordination_queue.py`: la priorità intera `0` è accettata come P0; il controllo resta limitato a 0–3 e rifiuta valori non interi.
2. `tests/test_coordinator_queue.py`: i record task del coordinatore possono puntare a `coordinator-tasks/`, `coordinator-results/` o `reviews/`. Per task conclusi il test accetta un report nel result dir oppure una review coordinatore canonica esistente.
3. `tools/validate_pc1x_parameter_patch.py`: il CLI rifiuta JSON con profondità strutturale superiore a 32 prima del parsing ricorsivo, riportando `invalid_json` ed exit code 2. Le parentesi nelle stringhe non vengono conteggiate. Il validatore rimane dry-run e `can_apply=false`.

## Regressione UI individuata e correzione

Il triage del coordinatore C-PC1X-044 ha esaminato la CI su `ca5890390ce8836d4c419720ad4d0aa99a2031a8`: **11 test strumentati eseguiti, 1 fallito** in `TabletMainActivityTest.kt:85`. L'assertion richiedeva che `OFFLINE` fosse già nel viewport dopo la ricreazione dell'Activity, mentre la schermata SysEx era scrollata. L'artefatto GitHub `14707655604` conferma anche che il titolo Advanced e le tab si comprimevano in portrait.

Nel branch ho corretto entrambi i punti:

- `Pc1xApp.kt`: titolo e pulsante PROGRAMS hanno una riga propria; sotto 900 dp le cinque tab vengono disposte su due righe. Questo impedisce al titolo di essere schiacciato nella vista portrait.
- `TabletMainActivityTest.kt`: dopo la ricreazione porta lo stato OFFLINE nel viewport e controlla che ADVANCED CONTROL, ARPEGGIATOR e PROGRAMS siano visualizzati per intero.

La CI GitHub sul commit `bdc842eec9483a3698046532cf67ff7a75b0146e` ha completato con successo build, unit test, controlli queue/validator e le due suite Android emulator (`tablet-offline-ux`, `emulator-fake-lifecycle`). Dopo questa esecuzione ho corretto due fragilità nei test Compose trovate sul tablet. Sul commit aggiornato `ecf65afa72bfb347bbc91e5123910da693a2934c` GitHub non ha avviato i job: l'annotazione riporta pagamenti account non riusciti o limite di spesa da aumentare. Non è un errore di compilazione o di test.

## Verifiche

| Verifica | Esito |
|---|---|
| Test mirati coda/coordinatore/JSON | 22 passati |
| Suite Python completa con `PYTHONPATH=.local-test-deps` | 273 passati |
| Generatore catalogo `--check` | PASS |
| `git diff --check` e JSON della coda | PASS |
| Gradle `testDebugUnitTest assembleDebug assembleDebugAndroidTest` dopo le modifiche Android | PASS, build in 38 s |
| Test JVM Gradle | 117 test, 0 fallimenti, 0 errori, 32 skip |
| CI iniziale su emulatore Android 11 | 11 test, 1 fallito a `TabletMainActivityTest.kt:85`; il commit `bdc842e` ha poi superato tutta la CI |
| CI GitHub sul commit `bdc842e` | PASS: `build`, `unittest`, `validate`, `validate-queue`, `external-patch-conformance`, `tablet-offline-ux` ed `emulator-fake-lifecycle` |
| CI GitHub sul commit `ecf65af` | BLOCCATA prima degli step per problema di billing GitHub: pagamenti account non riusciti o spending limit da aumentare |
| `assembleDebugAndroidTest` aggiornato | PASS dopo le correzioni dei test Compose |
| Suite strumentata sul Lenovo TB370FU Android 15 | PASS: 25 test su 25. La prima esecuzione aveva individuato un selettore Compose ambiguo; la seconda ha trovato un test che assumeva archivio sintetico assente. Entrambi i test sono stati resi ripetibili; l'ultima esecuzione completa è verde |
| QA visiva tablet | Screenshot reali landscape/portrait del Program Browser, pagina SysEx/diff, archivio sintetico e Sound Design Brief raccolti in `screenshots/` |
| Installazione APK via ADB Wi-Fi | PASS: APK debug installato e avviato; installato anche APK AndroidTest per la suite sul Lenovo |
| File chooser SAF end-to-end | Ancora da verificare: la suite copre import/parser e pannelli, ma non il ciclo reale apri/seleziona/esporta/riapri del picker di sistema |

Il tablet ha inoltre rilevato passivamente `CME Pro C2MIDI Pro` come dispositivo USB con 1 input e 1 output; la schermata Passive MIDI Inventory mostra entrambe le porte. La connessione MIDI foreground resta OFFLINE/non autorizzata, quindi non sono stati aperti porti, ricevuti messaggi o inviati MIDI/SysEx. Questo conferma soltanto che Android vede l'interfaccia, non ancora la comunicazione con la PC1X.

La review visuale è basata sugli screenshot raccolti; non è stata svolta una verifica TalkBack completa. Il test end-to-end del picker SAF resta da eseguire. La tastiera è stata collegata dall'utente; Android vede passivamente la CME, ma per questo task non è stata avviata una sessione MIDI.

## Artefatti

Gli APK debug e strumentazione restano locali e non sono committati; dimensioni e SHA-256 sono nel manifest.

Esito: le tre regressioni Python sono corrette; la CI sul commit `bdc842e` e 25/25 test Android strumentati eseguiti sul tablet passano. Due test Compose sono stati stabilizzati e verificati sul tablet; la CI del nuovo head non parte per il blocco billing GitHub. Restano anche il roundtrip del file chooser SAF e la verifica TalkBack. La PR resta draft e il task è bloccato in attesa dello sblocco billing/review.
