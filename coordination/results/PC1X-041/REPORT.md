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

## Verifica MIDI fisica supplementare — 2026-11-21

La sessione foreground sul Lenovo TB370FU è stata autorizzata in modalità **receive-only**. Android ha rilevato la CME Pro C2MIDI Pro e l'app ha mostrato `IN OK`, 1 porta MIDI IN disponibile e “MIDI reception ready”; l'app non ha aperto la porta TX durante la sessione read-only. Su più prove l'utente ha premuto tasti sulla PC1X, ma il log `PC1X-MIDI` non ha registrato messaggi RX.

Per verificare il percorso inverso, con autorizzazione esplicita dell'utente, ho aperto temporaneamente MIDI OUT via Android MIDI API e inviato:
- `90 3C 50` (Note On, canale 1, nota 60, velocity 80), tenuta 350 ms, poi `80 3C 00` (Note Off);
- la stessa nota tenuta 5 secondi, poi Note Off. L'utente ha confermato di averla sentita.
- test eco: `90 3C 40`, tenuta 200 ms, poi `80 3C 00`. Un ricevitore aperto sul MIDI IN della CME ha osservato **0 byte di ritorno**; l'utente ha confermato di aver sentito la nota.

Dopo lo scollegamento e ricollegamento dell'interfaccia, Android ha nuovamente enumerato la CME; la sessione receive-only è stata riaperta e le prove dei tasti PC1X non hanno comunque prodotto byte RX. Al termine la porta TX temporanea è stata chiusa; l'app PC1X Next è stata riportata alla sessione receive-only. Nessun SysEx o Program Change è stato inviato.

L'esito dimostra **MIDI OUT Android → CME → PC1X** con risposta udibile. **PC1X → CME → Android non è dimostrato**: nessun tasto PC1X è apparso in RX e il test eco non ha ricevuto dati. L'utente riferisce che il selettore fisico THRU/OUT sul retro della PC1X sembra guasto, non può essere spostato e la posizione attuale è sconosciuta. Perciò il selettore è un possibile limite del test RX, ma la causa non è isolata: la posizione non è stata osservata e restano possibili problemi del selettore, del percorso DIN di ritorno o della trasmissione/configurazione PC1X. L'eco assente non prova da solo un guasto del selettore.

La review visuale è basata sugli screenshot raccolti; non è stata svolta una verifica TalkBack completa. Il test end-to-end del picker SAF resta da eseguire.

## Artefatti

Gli APK debug e strumentazione restano locali e non sono committati; dimensioni e SHA-256 sono nel manifest.

## Sostituzione della build CI con verifica locale — 2026-11-21

La CI GitHub sul commit sorgente `ecf65afa72bfb347bbc91e5123910da693a2934c` non è partita per il limite di billing/spesa. Per non lasciare la build in attesa di GitHub Actions, ho verificato localmente il branch aggiornato `codex/pc1x-android-integrated-review`, HEAD `9670a44567850675a187c524871d3b0c8e4d0e6f`, in un worktree isolato.

| Verifica locale sul worktree | Esito |
|---|---|
| `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --no-daemon` | PASS, Gradle 8.9 / JDK 21 |
| Test JVM Gradle | 117 totali, 0 fallimenti, 0 errori, 32 skip |
| APK debug | Creato, 9.354.890 byte, SHA-256 `98d066e95ce772bada85c8f16bccd93f5810387e7f01778651c85bc898862f86` |
| APK AndroidTest | Creato, 5.181.348 byte, SHA-256 `e68c3d730c5b2b7ef92e36e9d9dfc999337a34ad488cffaecf0e419927e7f57b` |
| Suite Python completa | PASS, 273 test, Python 3.12.14, `capstone 5.0.9`, `jsonschema 4.26.0` |
| `compileall -q viewer tools` | PASS |
| Suite esterna patch / catalog coverage / code queue / coordinator queue | PASS, rispettivamente 16 / 6 / 2 / 4 test |
| `git diff --check` | PASS |

La compilazione ha emesso solo warning già non bloccanti: API Android deprecate e librerie native non stripabili, che vengono incluse nell'APK. La build locale sostituisce la verifica build/test che GitHub Actions non ha avviato; non viene presentata come esecuzione Linux o emulator CI. I 25/25 test strumentati sul Lenovo TB370FU e la QA visiva restano quelli già registrati sopra; non ho reinstallato l'app né eseguito nuovi test sul tablet in questa build locale.

Il dispositivo ADB Wi-Fi risultava collegato durante il controllo, ma non è stato modificato. La build non invia MIDI o SysEx.

Esito aggiornato: regressioni Python corrette, suite Python completa verde e build Android locale riuscita sul nuovo head. Il problema di billing GitHub non è più un blocco tecnico per compilazione e unit test. Il task resta **blocked esclusivamente** finché non sono verificati il roundtrip end-to-end del file chooser SAF e la revisione TalkBack completa. La PR #1 resta draft; nessun merge effettuato.
