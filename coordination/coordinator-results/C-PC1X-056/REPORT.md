# C-PC1X-056 — Review consegne A/B e gate APK (21/11/2026)

## Verifica diretta
- `PC1X-044`: report di audit offline ora presente. Il codec conosce solo frame osservati, nessun serializer generale, nessun payload installabile Aurora Lead, allowlist **0/56**. Esito della preparazione: **accettabile come analisi/preflight**, non come trasferimento di due suoni. Nessuna prova MIDI/hardware dichiarata.
- `PC1X-051`: `android/.../pc1x/SoundTrialReadiness.kt` calcola stati, `CurrentPc1xSoundTrials` contiene due evidenze mancanti; `ui/TwoSoundTrialPanel.kt` mostra Solar Lead User001 e Aurora Lead, senza picker e con due pulsanti sempre disabilitati. Il pannello non ha callback TX; il comparatore SysEx rimane in diagnostica. Report: Gradle BUILD SUCCESSFUL, JVM 128 casi (32 skipped), tablet ADB **30/30**; sono prove **dichiarate dall'esecutore** e corredate da manifest/log, non rieseguite dal coordinatore. **Accettare PC1X-051 come UI di preparazione read-only**, con caveat che i suoni non sono collegati a payload pronti e nessun invio è implementato.
- `PC1X-045`: release privata `pc1x-next-v0.1.0-debug-r2-20261121` e SHA asset `b3074405a7b00bcffaa560f20ce80ede5a9abe94d9ebfb2620c61d0b1bfc5f8c` risultano nel report/manifest. **Sorgente release `2af075b5b29a149b3b6574ee78952f09cbd09496`**, antecedente all'implementazione A/B `25bd3c61a69c0bc27ea597200c46ca17dfa9b8b2` e al test fix `c53e1f05201597d841c913983482c94c42d49c9c`. La nuova build A/B esiste **solo come APK local_only** (manifest PC1X-051, SHA `fa139e15ad68bea415c27450748977a61a2e8d94d8c356f7af84043ba8769ef3`), non come release GitHub. **Non presentare la release r2 come contenente i due suoni.**
- GitHub Actions: `fetch_commit_workflow_runs` sul commit `c53e1f` restituisce zero run; l'API disponibile filtra solo trigger PR, dunque **non prova** assenza di ogni workflow. Le prove Android di Codex sono locali/ADB, non CI GitHub verificata in questa review.

## Decisioni e follow-up
1. **PC1X-044:** accettazione limitata a preparazione offline; non soddisfa alcun gate di trasferimento.
2. **PC1X-051:** accettazione limitata alla UI sicura A/B, con pulsanti disabilitati; non è una prova di ascolto.
3. **PC1X-045:** lasciare `submitted` fino ad aggiornamento documentato della release oppure accettare come snapshot storico solo se il proprietario non necessita UI A/B. Qui si sceglie **richiesta correzione**, senza alterare il task Codex: occorre una release successiva basata almeno su `c53e1f`, build/test/hash e controllo di download, mantenendo r2 intatta come storico.
4. **Gate permanente:** ogni affermazione «scarica l'ultima app con funzione X» richiede `source_commit` APK che includa il commit X, SHA-256 asset scaricato e confronto con hash del manifest, build/install test e nota su limiti hardware. Vietato equiparare una build locale alla release pubblicata.

## Limiti
Nessuna compilazione o installazione eseguita dal coordinatore; nessun accesso a payload proprietari. I log e i manifest sono evidenze dell'esecutore, non ripetizione indipendente.
