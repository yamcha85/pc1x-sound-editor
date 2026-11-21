# PC1X-041 — gate di regressione e QA PR Android #1

Data: 2026-11-21  
Branch: `codex/pc1x-android-integrated-review`  
PR: [#1](https://github.com/yamcha85/kurzweil-pc1x-research/pull/1) (rimane draft; nessun merge)  
Base sincronizzata prima delle modifiche: `8f38e3fba71b5d01de0df9a795a2857203941364`.

## Correzioni alle tre regressioni

1. `tests/test_coordination_queue.py`: la priorità intera `0` è accettata come P0; il controllo resta limitato a 0–3 e rifiuta valori non interi.
2. `tests/test_coordinator_queue.py`: le schede concluse possono essere rappresentate da file in `coordinator-tasks/`, `coordinator-results/` o `reviews/`. Per task conclusi il test accetta il report in `result_dir/REPORT.md`, oppure una review coordinatore canonica già esistente. Verifica sempre che il file referenziato esista.
3. `tools/validate_pc1x_parameter_patch.py`: il CLI rifiuta JSON con profondità strutturale superiore a 32 prima del parsing ricorsivo, mantenendo il risultato `invalid_json` e codice di uscita 2. Parentesi quadre/graffe nelle stringhe non contano come nesting. Il validatore resta solo dry-run e `can_apply=false`.

## Verifiche

| Verifica | Esito |
|---|---|
| Suite mirata coda, coordinatore e patch JSON | 22 test passati |
| Suite Python completa con `PYTHONPATH=.local-test-deps` | 273 test passati |
| `python tools/generate_android_parameter_catalog.py --check` | PASS |
| `git diff --check` e validità JSON della coda | PASS |
| Gradle clean build: `testDebugUnitTest assembleDebug assembleDebugAndroidTest` | PASS; APK debug e APK strumentazione prodotti |
| Test JVM Gradle | 117 test; 0 fallimenti, 0 errori, 32 skip |
| `connectedDebugAndroidTest` su Lenovo TB370FU Android 15 | BLOCCATO prima dell’avvio dei test: UTP `DeviceProviderProfileManager.writeToFile` → `FileNotFoundException: Invalid file path`; report indica 0 test eseguiti sul dispositivo |
| Installazione manuale APK via ADB Wi-Fi | BLOCCATA: trasferimento termina con `adb: error: failed to read copy response: EOF`; anche un push da 512 KiB si interrompe. Il device resta visibile in `adb devices`, ma l’APK nuovo non è stato installato |

La UI aggiornata non è quindi stata validata sul tablet: nessuna dichiarazione di verifica fresca per ricerca/layer, portrait/landscape, accessibilità o roundtrip del file chooser. Non sono stati collegati tastiera o MIDI; non è stato inviato MIDI/SysEx. Il runner UTP e il trasferimento ADB sono due ostacoli distinti.

## Artefatti

Gli APK restano locali, non committati:

- `android/app/build/outputs/apk/debug/app-debug.apk` — SHA-256 `4db6b5cd75be2826e9c6856bf9ddb198f41b58fbffb1018084782fab766ed988`, 9,338,507 byte.
- `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk` — SHA-256 `b13b09a181b53a39cd181c424f4a717b5730dc8ef158d58b8a404a5f91742938`, 5,180,954 byte.

Esito: regressioni corrette e test locali passano; il gate QA tablet resta aperto. La consegna è sottoposta al coordinatore per review, senza merge automatico.
