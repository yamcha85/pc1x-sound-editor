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
