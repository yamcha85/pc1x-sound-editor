# PC1X-053 — QA end-to-end SAF e backup locale

**Esito:** consegna `submitted`. La prova su tablet del percorso sintetico Program → backup SAF ha completato un roundtrip binario identico. Alcuni gate accessori richiesti non sono dimostrati integralmente su tablet; sono distinti qui sotto.

## Ambiente e artefatti

- Sorgente: commit `e36257eff50de1d0c91707c29d3505361c4c75a8` (`main`).
- Tablet: Lenovo TB370FU, Android 15 / API 35, ADB wireless; nessun cavo USB al PC.
- App r3 usata per le prove manuali: `pc1x-next-v0.1.0-debug-r3-20261121.apk`, `versionName=0.1.0`, `versionCode=1`, build variant debug, SHA-256 `29C1C9A641FA4CA4F30147EFB01001EB15F2792587764494ED8FBEF95D0737C3`.
- La schermata About della r3 riporta source commit `49ad34fd930b`; l'APK debug compilato dal checkout del task ha SHA-256 `1F73E0392D04C6CE14E2B75CA49623EF9BE0E47A735514B6E265A82CFF585EA8`.
- Fixture usata: vettore `frame1` sintetico in `android/app/src/test/resources/research-codec-vectors.tsv`; nome decodificato `Synthetic`, 1 layer, 623 byte. Non è un dump o Program reale.

## Build e test

Da `android/`:

```powershell
$env:ANDROID_HOME='C:\Users\Giuseppe\AppData\Local\Android\Sdk'
.\gradlew.bat :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
$env:ANDROID_SERIAL='adb-HA1Z9LLX-wGg4OB._adb-tls-connect._tcp'
.\gradlew.bat :app:connectedDebugAndroidTest
```

Entrambi i comandi terminano `BUILD SUCCESSFUL`. Unit JVM: 128 test, 0 fallimenti, 0 errori, 32 skipped. Android strumentali sul TB370FU: 30 test, 0 fallimenti, 0 skipped. La suite è stata eseguita con un solo seriale mDNS dopo aver scollegato il duplicato ADB diretto; al termine è stato reinstallato l'APK r3 già fornito.

## Verifiche SAF sul dispositivo

| Prova | Esito osservato |
|---|---|
| Import Program SysEx sintetico con DocumentsUI | Riuscito. La schermata mostra `Synthetic · 1 layers · 623 bytes`, checksum valido e `Original / draft: identical · no changes`. La vista dichiara che editing e trasferimento sono indisponibili. Screenshot redatto: [synthetic-program-imported.png](screenshots/synthetic-program-imported.png). |
| CreateDocument e salvataggio backup | Riuscito in `Download/Synthetic-original-local-backup.json`, 1.782 byte. Il file è stato riletto via ADB e analizzato localmente: schema `pc1x-local-program-backup/1`, Program `Synthetic`, frame embedded 623 byte. SHA-256 del frame estratto e del SysEx sorgente coincidono entrambi: `F4B7827A85304113DFE25CE5B004CE25C5A61B193EF0600DDB30C43F608E574B`. SHA-256 del JSON di backup: `4D5ADC891E3F600BB0F26B8047E8E98C8EEAD6C1B2735F38E2260997694723B8`. Roundtrip byte-identico: **sì**. |
| Annullamento OpenDocument | Riuscito: Back da DocumentsUI ritorna a `MainActivity`; nessun local snapshot viene creato e nessuna modifica/applicazione avviene. |
| Annullamento CreateDocument | Il picker è stato aperto e annullato con Back; non è apparso un secondo file. L'unico JSON resta quello del salvataggio riuscito. |
| JSON valido sintetico | Il fixture v0.1 si carica dal picker; anteprima `NOT APPLICABLE · no changes sent or staged`. I valori/range restano `UNKNOWN`, nessuna modifica è applicabile. |
| JSON con chiave duplicata | Rifiutato in anteprima con `Invalid JSON object`; resta `NOT APPLICABLE`. |
| Claim OS 2.02 contro il contesto non verificato | La UI non afferma di avere rilevato una incompatibilità: riporta `Source identity, OS and snapshot hash cannot be verified locally` e mantiene `NOT APPLICABLE`, senza staging/apply. È fail-closed, ma non un confronto automatico con l'OS reale. |
| Oversize/malformed JSON | Esiti precedenti sul tablet sono riportati in `PC1X-048/REPORT.md` (66.052 byte rifiutati; JSON troncato rifiutato). Non sono stati ripetuti come nuova evidenza PC1X-053. |
| Rotazione/background | Il layout è rimasto attivo durante il cambio temporaneo portrait/landscape. La ripresa dopo Home è già registrata in PC1X-048 con la stessa release r3; non la dichiaro come nuova prova indipendente in questo task. Le impostazioni di rotazione sono state ripristinate. |

## Limiti e sicurezza

- Non è stata simulata su tablet una destinazione SAF che neghi la scrittura. I test JVM coprono `SecurityException` in lettura e gli errori/hash/schema del backup, ma non sostituiscono una verifica CreateDocument con provider negante.
- Il frame SysEx invalido sintetico è stato selezionato durante la prova esplorativa, ma l'errore non è stato osservato in modo abbastanza netto nella UI per dichiarare superato il gate device-side; i test JVM `ResearchProgramImportTest` coprono frame invalidi, limite 1.500 byte, IOException e SecurityException.
- Nessun file di backup o dump è stato aggiunto al repository. Fixture e output sintetici temporanei sono stati rimossi dal tablet dopo le verifiche.
- Nessun dispositivo MIDI è stato rilevato; nessuna trasmissione MIDI/SysEx, scrittura Program, firmware o test sulla PC1X.

## Fonti

`LocalProgramBackup.kt`, `AndroidResearchProgramImporter.kt`, `ResearchProgramImport.kt`, `ExternalPatchPreview.kt`, `ParameterCatalogPanel.kt`, `Pc1xApp.kt`; report PC1X-048/050. La validazione di un frame sintetico non dimostra compatibilità con un Program della PC1X né abilita restore.
