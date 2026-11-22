# PC1X-048 — proposta JSON esterna e anteprima bloccata

La funzione era già presente in `ParameterCatalogPanel` e `ExternalPatchPreview`; questa consegna completa il campione sintetico, il prompt esterno e le prove riproducibili senza introdurre AI integrata o rete.

- Input: `schemas/pc1x-ai-parameter-patch.schema.json`, versione 0.1, `dry_run`, target ID, layer 0-based, expected/proposed, provenienza OS/Program/hash.
- SAF `Open JSON` legge UTF-8 con errori decodifica fail-closed e limite 65.536 caratteri; il paste ha lo stesso limite. Nessun permesso persistente o rete.
- Parser rigoroso rifiuta chiavi duplicate, campi extra, trailing input, nesting oltre 32, JSON malformato/non finito. Il preview controlla versione/strumento/mode, source hash, ID sconosciuti, layer, duplicati, tipi, valori uguali e massimo 256 cambi.
- Un hash del frame può confermare solo l'identità dei byte di quel frame; modello, OS, slot, valore corrente e range non sono inferiti. Il pannello mostra queste lacune e `NOT APPLICABLE`; `canApply` resta sempre false, niente stage/undo/apply/TX.
- `sample-patch.synthetic.json` e la copia in `android/app/src/test/resources/external-patch-synthetic.json` hanno Program/OS fittizi e SHA tutto zero. Non sono un dump PC1X e il preview deve bloccarli. Il prompt esterno in `EXTERNAL-AI-PROMPT.md` vieta offset/scale/valori inventati.

Verifiche: test JVM di `ExternalPatchPreview` includono JSON valido ma sempre bloccato, schema errato, chiavi duplicate, estensioni, input troppo profondo/lungo, ID sconosciuto, tipi errati, patch duplicate e hash/numero layer sintetici. Il test tablet `syntheticExternalJsonShowsBlockedPreview` esercita il fixture sintetico e verifica `NOT APPLICABLE`, range UNKNOWN e non autorizzazione. Screenshot del tablet: `../PC1X-045/screenshots/tablet-json-preview-landscape.png`. Non è stata collegata la PC1X. Compatibilità: schema 0.1 invariato. SAF import è disponibile nella UI ma non è stato testato sul tablet in questa attività.

## Follow-up alla review PC1X-048 — 21 novembre 2026

La review ha segnalato che il prompt non spiegava abbastanza precisamente i vincoli su OS e SHA. Ho aggiornato `EXTERNAL-AI-PROMPT.md`: `mode` deve essere `dry_run`; `layer_index` è un intero 0-based da 0 a 3; OS e Program identity vanno copiati soltanto dallo snapshot o dichiarati `UNKNOWN`; `source_program.sha256` deve essere l'esatto SHA-256 lowercase di 64 caratteri dello snapshot fornito. Se manca, il modello deve chiedere il file e non inventare l'hash. I valori non provati devono essere la stringa `UNKNOWN`.

Aggiunto `tests/test_external_patch_schema_prompt_parity.py`, che controlla questi invarianti tra schema JSON, fixture sintetica, prompt e parser Android (`ExternalPatchPreview`). Esito: **1 test passato**. `:app:testDebugUnitTest`: **BUILD SUCCESSFUL**, test JVM 128 totali, 0 failure/error, 32 skipped. Log nel manifest aggiornato.

Resta non eseguita la verifica interattiva richiesta dalla review: `adb devices -l` non mostra tablet/emulatori e nel SDK non è installato Android Emulator né un system image. Il tentativo di installare i pacchetti Emulator/API 35 con `sdkmanager` non ha prodotto output o file dopo oltre due minuti ed è stato interrotto. Non dichiaro quindi verificati il picker SAF, rotazione/background, cancellazione, export `CreateDocument` o hash roundtrip. Nessuna tastiera o MIDI coinvolti, nessun payload/dump aggiunto. PC1X-048 resta **submitted, non accepted** finché il test SAF reale non viene eseguito.

## Follow-up review QA — tablet (2026-11-22)

### Ambiente e versione
- Dispositivo: Lenovo TB370FU, Android 15 / API 35; app `it.giuseppe.pc1xcontrol`, PC1X Next 0.1.0 (`versionCode=1`), build variant `debug`.
- ADB wireless: connessione al tablet; nessun collegamento USB al PC. App non ha rilevato una periferica MIDI (`No MIDI interface`). Nessuna tastiera PC1X collegata.
- APK r3 installato: `pc1x-next-v0.1.0-debug-r3-20261121.apk`, SHA-256 `29C1C9A641FA4CA4F30147EFB01001EB15F2792587764494ED8FBEF95D0737C3`; schermata About riporta source commit `49ad34fd930b`.

### Build e regressioni
- Da `android/`: `$env:ANDROID_HOME='C:\Users\Giuseppe\AppData\Local\Android\Sdk'; .\gradlew.bat :app:testDebugUnitTest :app:assembleDebug` — **BUILD SUCCESSFUL**. JUnit XML: 128 test, 0 failure, 0 error, 32 skipped. Output: `tablet-qa-gradle.log`.
- Da root: `python -m unittest tests.test_external_patch_schema_prompt_parity` — **1 test passato**.
- `:app:connectedDebugAndroidTest`: il primo tentativo con due seriali ADB riferiti allo stesso tablet ha completato i 30 testcase ma Gradle non ha ricevuto il risultato UTP. Ripetendo con il solo seriale mDNS, Gradle è terminato **BUILD SUCCESSFUL**: 30 test, 0 failure, 0 skipped (`tablet-connected-android-test-retry.log`). L APK r3 è stato reinstallato e riavviato dopo la suite.

### Flusso SAF eseguito
1. `Open JSON` → `Download/pc1x-048-valid-synthetic.json` (792 byte, fixture inventata) → `Preview`: UI `NOT APPLICABLE · no changes sent or staged`, 56 candidati read-only, 0 editabili; identità sorgente, OS e hash non verificabili; valore corrente e range `UNKNOWN`; modifica non autorizzata. Nessuno staging/apply.
2. Selezione del JSON troncato da 18 byte → Preview: `Invalid JSON size or nesting`; resta `NOT APPLICABLE`.
3. Selezione del JSON sintetico da 66.052 byte → errore `Unable to load file or file too large`; il file non viene inserito nel campo.
4. Picker Android aperto e annullato con Back: `DocumentsUI PickActivity` ritorna a `MainActivity`; anteprima valida resta `NOT APPLICABLE`.
5. Con anteprima valida caricata, rotazione tablet da ROTATION_90 (landscape) a ROTATION_0 (portrait): schermata e preview si ricompongono senza crash, mantenendo fixture e risultato bloccato. Le impostazioni di sistema sono state ripristinate (accelerometer rotation 1, user rotation 0).
6. Background/foreground tramite Home e riapertura dell'Activity: ritorno a `MainActivity`, nessun crash. Il percorso torna alla schermata Programs; il pannello esterno può essere riaperto.
7. `Save registry` tramite `CreateDocument`: salvato `Download/pc1x-048-registry-synthetic.json`, poi letto via ADB solo per verificare il file prodotto. JSON valido, schema 0.1, 56 descrittori `candidate_read_only`, nessun campo `raw_bytes`; 7.194 byte, SHA-256 `7263262BFE5D2031615244CB61248C98D395B825C565A785DE29C6903BDA8734`. È metadato locale dell'app, non un Program o dump della tastiera.

### Sicurezza e limiti
- Logcat filtrato `PC1X-MIDI`: 0 byte / nessun evento; UI offline senza dispositivo MIDI. Nessun MIDI TX, SysEx, Program write, firmware o file Program reale.
- Screenshot sintetici: `saf-valid-preview.png`, `saf-malformed-preview.png`, `saf-oversize-loaded.png`, `saf-cancel-picker.png`, `saf-after-rotation.png`, `saf-registry-saved.png`.
- L'export testato è il registro metadati read-only di PC1X-048. Il roundtrip di un archivio Program SysEx sintetico, storage negato e restore completo appartengono al successivo gate PC1X-053 e non sono dichiarati completati.
- PC1X-048 resta `submitted`: il percorso SAF richiesto dalla review è ora documentato; accettazione riservata al coordinatore.
