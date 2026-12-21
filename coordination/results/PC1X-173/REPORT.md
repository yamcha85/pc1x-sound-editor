# PC1X-173 — Riferimenti FX read-only con contesto

**Esito: accepted in self-review, non indipendente.** L'ispettore SysEx Android ora separa i byte raw dai soli punti del catalogo FX dichiarati per selettore FX-A, Mix Chorus sotto FX-A 200 e Reverb Time sotto FX-B 18.

## Consegna

- Base task `e3d8d813fb3cfde27e752282365074fc0c3027ae`; claim `7a11e16841335b46d7018b26b7cbab0e30890bd9`; preregistrazione `f16649991fb3fa0e06a2b8e9484cfd823dfe9842`.
- Codice testato `5a257a678ea705c690acdce4c8604354634ad6bc` sul branch locale `codex/pc1x-173-fx-evidence-ui`.
- L'app mostra raw e offset per le tre coordinate catalogate, contesto dichiarato Solar Lead/User 001/OS riportato 1.01, provenienza e dipendenze/limiti. Una label è sempre "reference only", non un'impostazione verificata del frame.
- I punti vengono letti dall'asset Android `pc1x-program-common-fx-observed.json`, mantenuto byte-identico al catalogo canonico in `evidence/`; un test Python controlla la parità. Le nuove note di dipendenza nel catalogo riassumono limiti già presenti nei report PC1X-157/159, senza aggiungere osservazioni o dati di dump.
- I valori non osservati e gli altri byte restano raw/UNKNOWN; la UI segnala in particolare che `body+49` è usato solo come candidato raw per il contesto Reverb e che il suo significato non è verificato. Rimossi dall'ispettore i nomi/etichette non coperti dal catalogo (altri effetti FX-B, routing, Mix Delay, HF Damping, Size Scale e Density).
- Nessuna modifica a serializer, export, allowlist, editor, report v1–v3 o trasmissione.

## Verifiche

- `python -m unittest tests.test_decode_pc1x_fx_observed -q`: **5/5 PASS**; asset Android e JSON canonico identici.
- `ExperimentalFxInspectorTest`: **5/5 PASS** su frame sintetici, inclusi punti dichiarati, mismatch di contesto, raw fuori catalogo, catalogo fail-closed e frame alterato.
- `python tools/run_task_checks.py --base e3d8d81`: **PASS 12/12**, scope `full`, HEAD pulito `5a257a678ea705c690acdce4c8604354634ad6bc`; suite Python **544 test, 2 skip**. Test JVM complessivi **163, 0 failure, 29 skip**; i cinque test FX mirati passano.
- Il gate ha compilato/assemblato l'APK Debug e l'APK AndroidTest. `FxEvidencePanelTest` è stato compilato ma non eseguito: nessun emulatore/dispositivo installato o avviato.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-95hg7qsy`.

## Limiti e revisione

Program/slot/OS installato, restore e provenienza del frame ispezionato non sono autenticati; un raw che coincide con un punto dichiarato non prova il valore sonoro, un dominio generale o la scrivibilità. Non eseguiti CI, UI runtime/tablet, MIDI, audio, installazione o test fisici. Branch locale non pubblicato; stato PR non verificato.

La decisione è una self-review dell'esecutore, non una review indipendente.
