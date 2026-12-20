# C-PC1X-083 — Costi del gate e build duplicate

**Risultato:** ridotti i controlli ripetuti soltanto per documentazione/metadati, eliminate le scritture PC1X-047 nei checkout e attivata la cache Gradle condivisa. Codice, schemi, fixture, contratti e ogni caso dubbio continuano a usare il gate completo.

## Misure e modifiche

- Baseline dai log reali `pc1x-checks-kkpxgh82`: Android **87,1 s**, suite Python **16,9 s**. Un gate documentale `pc1x-checks-eslkierm` eseguiva ancora **17,8 s** di Python.
- `--base` ora ammette il percorso focused solo per un diff non vuoto di Markdown, tre code JSON e manifest sotto `coordination/results/` o `coordination/coordinator-results/`. Altri JSON, script, codice, schemi, fixture, path vuoti, basi non valide ed errori Git tornano al percorso completo.
- Una prova reale con Markdown+manifest temporanei ha prodotto `scope=metadata-only`, **3/3 PASS**, con step da 0,2/0,3/0,3 s; `full-suite` e Android sono esplicitamente `NOT RUN`. I log sono `%LOCALAPPDATA%/Temp/pc1x-checks-23i4r1__`; la prova Markdown-only era 2/2. I file temporanei sono stati eliminati.
- Il gate completo ha eseguito davvero tutti i 12 controlli su `04d448323fea69b7528ae838e668ca1a90a5391b`: **12/12 PASS**, 512 test Python raccolti, **510 passati e 2 saltati**, JVM/APK/AndroidTest compilati. Log `%LOCALAPPDATA%/Temp/pc1x-checks-za7vsd65`.
- Il builder PC1X-047 accetta ora una directory di output; i test usano un temporaneo e verificano che REPORT e inventario Git non cambino. Il gate completo ha lasciato il checkout pulito: nessun ripristino più necessario.
- `org.gradle.caching=true` riusa la cache locale condivisa. Una seconda build Android sullo stesso SHA ma da un worktree distinto è passata in **87,8 s** con **39 task FROM-CACHE**. Log `%LOCALAPPDATA%/Temp/opencode/pc1x-083-cache-second.log`. La prima build con cache ha impiegato 247,8 s in un contesto con possibile concorrenza e popolamento: questi dati dimostrano il riuso, non una percentuale di velocizzazione generale.
- La guida del coordinatore evita una seconda build quando lo stesso SHA/albero ha già un gate completo verificato tramite CI o log accessibile; un semplice esito riferito senza evidenza non basta. Probe e review restano distinti.

## Verifiche mirate

`python -m unittest tests.test_run_task_checks tests.test_parameter_discovery_inventory -v`: **10/10 PASS**, inclusi manifest ammessi, JSON/script/codice esclusi, input vuoti/basi invalide fail-closed e conservazione degli artefatti storici. Il gate completo include questi test.

## Limiti

Non sono stati misurati euro, token, cache del provider o risparmi monetari. I tempi sono locali e variabili; la cache non elimina task non cacheabili né la configurazione Gradle. Nessuna modifica a UI, MIDI, allowlist, parametri o comportamento applicativo. Nessun hardware, dispositivo, emulatore, installazione o esecuzione strumentale; AndroidTest è soltanto compilazione. CI non verificata. Nessuna modifica globale a modelli, billing o ambiente utente.
