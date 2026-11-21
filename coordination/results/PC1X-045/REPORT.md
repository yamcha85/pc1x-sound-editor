# PC1X-045 — APK Android distribuibile e smoke test offline

**Stato esecutore:** consegnato. **Branch:** `main`. **Commit del codice app incluso nell'APK:** `2af075b5b29a149b3b6574ee78952f09cbd09496`.

## APK

- Release privata: https://github.com/yamcha85/kurzweil-pc1x-research/releases/tag/pc1x-next-v0.1.0-debug-r2-20261121
- Asset: `pc1x-next-v0.1.0-debug.apk` (9,750,537 byte)
- SHA-256: `b3074405a7b00bcffaa560f20ce80ede5a9abe94d9ebfb2620c61d0b1bfc5f8c`
- Package/version: `it.giuseppe.pc1xcontrol`, `0.1.0` / version code 1; min API 23, target API 35; firma debug.
- Copia locale: `C:\Users\Giuseppe\Downloads\PC1X-Next\pc1x-next-v0.1.0-debug.apk`.

La release è stata creata nel repository privato e l'asset è stato caricato via GitHub Releases. Il file non è stato aggiunto al repository sorgente. Il link richiede l'accesso GitHub al repository.

## Build e verifiche

Ambiente: Windows, Android SDK sotto `%LOCALAPPDATA%\Android\Sdk`, Gradle wrapper del repository.

- `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` — BUILD SUCCESSFUL; 42 casi JVM riportati, 32 marcati skipped dal suite (0 failure/error). Gradle ha generato `SOURCE_COMMIT=a9df4c0f0f59` dal checkout `main`.
- Sul tablet il report strumentale ha eseguito 28/28 casi con `OK (28 tests)` via `adb shell am instrument -w it.giuseppe.pc1xcontrol.test/androidx.test.runner.AndroidJUnitRunner`; include catalogo, JSON sintetico bloccato e cattura screenshot.
- L'esecuzione Gradle `connectedDebugAndroidTest` completa i test ma fallisce nella raccolta UTP del risultato: `Failed to receive the UTP test results`. Un nuovo avvio UTP ha fallito prima dei test con `DeviceProviderProfileManager.writeToFile: Invalid file path`. Il log HTML/XML del primo avvio riporta 28 test, 0 failure; il comando diretto ADB ha fornito l'esito finale indipendente del runner.
- Corretto il selettore del test UI: su tablet la tab visibile è `PARAMS`, mentre il test cercava `PARAMETERS`.

## Smoke test sul tablet

Dispositivo Lenovo TB370FU, Android 15/API 35, collegato esclusivamente via ADB Wi-Fi (`192.168.1.79:45705`). APK e test APK installati con `adb install -r`; il test strumentale diretto è stato eseguito; l'app è stata poi avviata con `adb shell monkey -p it.giuseppe.pc1xcontrol 1`.

Verificato nella UI reale: avvio in `OFFLINE`, `No MIDI interface`, default `Stereo Grand`, navigazione al catalogo Advanced → Params, testo `READ ONLY · 56 CANDIDATE FIELDS · 0 EDITABLE`, identità Program e valori non osservati marcati UNKNOWN. Screenshot catturati sul tablet:

| Evidenza | Dimensione | SHA-256 |
|---|---:|---|
| `screenshots/tablet-startup-latest.png` | 242,202 | `a73e2aabe691c22dbcf3a6f0cdc8b0caa1d3bf593238e551c8289ad74ae26c79` |
| `screenshots/tablet-browser-landscape.png` | 244,364 | `34e73886d72bf70f23ada7f96c26b76cbb819ec8b847cb8ea552d2e139261691` |
| `screenshots/tablet-parameters-landscape.png` | 235,842 | `2178dd0d080ec142661a31f893cd982bbf2a54036c4c59a16d9b994505a81884` |
| `screenshots/tablet-json-preview-landscape.png` | 253,634 | `52d35a8dbd70ca2e7204f1ba506f41415c9c0a1fa3abca31e34f92810b6f7bc3` |

Il tablet non aveva un'interfaccia MIDI enumerata; la UI è rimasta offline. Non è stato connesso un cavo MIDI, non è stata richiesta autorizzazione USB, e non è stato trasmesso alcun messaggio MIDI/SysEx. Questo smoke test non valida comunicazione PC1X.

Vedere [USER-INSTALL.md](USER-INSTALL.md) per installazione e verifica SHA. Log conservati sotto `logs/`; il README distingue il difetto di report UTP dal risultato diretto del test runner.
