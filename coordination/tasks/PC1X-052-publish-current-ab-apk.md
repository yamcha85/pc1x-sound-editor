# PC1X-052 — Pubblicare APK aggiornato con SOUND TEST A/B (senza TX)

**Priorità P0 · Owner Codex · dipendenze PC1X-045 e PC1X-051 accepted.** Non sostituisce l'APK r2 storico; pubblica un nuovo asset/versione riconoscibile.

## Problema verificato
La release privata `pc1x-next-v0.1.0-debug-r2-20261121` di PC1X-045 dichiara source commit `2af075b5b29a149b3b6574ee78952f09cbd09496`. La UI A/B è stata aggiunta in `25bd3c61a69c0bc27ea597200c46ca17dfa9b8b2`, poi testata/fissata in `c53e1f05201597d841c913983482c94c42d49c9c`. L'APK A/B attuale è **local_only** (PC1X-051 manifest), non scaricabile dalla release r2. Non dire che r2 contiene A/B.

## Implementazione richiesta
1. Sincronizzare main, verificare che i commit della UI A/B siano antenati del checkout. Leggere `coordination/results/PC1X-045/REPORT.md`, `PC1X-051/REPORT.md`, manifest, `android/README.md`, `TwoSoundTrialPanel.kt` e `SoundTrialReadiness.kt`.
2. Identificare commit HEAD esatto, `SOURCE_COMMIT`, applicationId, versionCode/versionName e firma. Evitare installazioni non autorizzate su dispositivi diversi dal tablet di test già usato dall'esecutore.
3. Eseguire `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` e strumentali se il tablet di test è disponibile; riportare conteggi, skipped, errori UTP separatamente dai risultati ADB. Verificare esplicitamente che tab `SOUND TEST` mostri A/B con pulsanti **disabilitati** e che il comparatore SysEx rimanga secondario.
4. Generare APK **dopo** build del commit contenente A/B; hash SHA-256 e byte size. Verificare `SOURCE_COMMIT` dentro BuildConfig/About contro HEAD, niente commit successivi nascosti nel binario.
5. Pubblicare in **nuova release privata** un asset APK con nome/tag distinto da r2. Scaricare il file dalla release usando le credenziali GitHub appropriate, confrontare SHA-256 e byte size con quello generato. Non includere .syx/dump, ROM, audio o segreti.
6. Aggiornare guida utente e link release indicando chiaramente: A/B sono **schede preparatorie** senza Program installabile, non c'è invio MIDI né prova audio, allowlist 0/56; il file picker diagnostico non serve per A/B. Avvisare se aggiornare una versione installata conserva i dati solo quando effettivamente verificato.
7. Report `coordination/results/PC1X-052/REPORT.md` e manifest con URL asset, SHA, commit sorgente, versione, test reali, differenze da r2, limitazioni. Non dichiarare distribuzione conclusa se non riesci a scaricare l'asset dalla release.

## Acceptance gates
- [ ] APK nuovo verificato scaricabile, commit contenente `c53e1f` (o successivo) e versione identificabile.
- [ ] Hash del file scaricato corrisponde esattamente all'APK testato.
- [ ] A/B visibili e disabilitati, nessun file picker A/B, nessun percorso TX da SOUND TEST.
- [ ] Nessuna modifica alla coda del coordinatore, nessun task Android concorrente duplicato.
- [ ] Log e report realistici, eventuali blocchi documentati; nessun test PC1X reale senza consenso.

**Nota:** non richiede di abilitare il trasferimento dei suoni: PC1X-044 ha esplicitamente gate chiusi.
