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

Il nuovo esito CI per queste correzioni è ancora da acquisire; il gate strumentato non è dichiarato superato.

## Verifiche

| Verifica | Esito |
|---|---|
| Test mirati coda/coordinatore/JSON | 22 passati |
| Suite Python completa con `PYTHONPATH=.local-test-deps` | 273 passati |
| Generatore catalogo `--check` | PASS |
| `git diff --check` e JSON della coda | PASS |
| Gradle `testDebugUnitTest assembleDebug assembleDebugAndroidTest` dopo le modifiche Android | PASS, build in 38 s |
| Test JVM Gradle | 117 test, 0 fallimenti, 0 errori, 32 skip |
| Vecchia CI su emulatore Android 11 | 11 test, 1 fallito a `TabletMainActivityTest.kt:85`; correzione sopra, nuova CI in attesa |
| `connectedDebugAndroidTest` locale su Lenovo TB370FU Android 15 | BLOCCATO prima dei test: UTP `DeviceProviderProfileManager.writeToFile` → `FileNotFoundException: Invalid file path` |
| Installazione manuale APK via ADB Wi-Fi | BLOCCATA: trasferimento termina con `adb: error: failed to read copy response: EOF`; anche un push da 512 KiB si interrompe. Il device resta visibile ma il nuovo APK non è installato |

La QA visiva sul Lenovo e i test recenti su ricerca/layer, accessibilità e roundtrip file chooser restano da completare. Nessuna tastiera o interfaccia MIDI è stata collegata; non sono stati inviati MIDI/SysEx.

## Artefatti

Gli APK debug e strumentazione restano locali e non sono committati; dimensioni e SHA-256 sono nel manifest.

Esito intermedio: le tre regressioni Python sono corrette, il layout portrait e l'assertion CI sono stati aggiornati. La PR resta draft finché la nuova CI non conferma il percorso.
