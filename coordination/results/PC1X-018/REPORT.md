# PC1X-018 — anteprima offline; editing bloccato

Nel progetto canonico PC1X Next, l'import SAF crea una sessione che verifica il frame con `ResearchProgramCodec`, mantiene copie private in memoria dell'originale e del draft e mostra nome, layer, dimensione, checksum osservato e confronto senza differenze. La UI indica **preview only** e mantiene Undo/Reset disabilitati: non espone alcun controllo modificabile o invio, export o scrittura file. Il decoder non riconosce la versione OS dal frame. La ricerca su Solar Lead è limitata al backup specifico; l'oggetto esistente `ExperimentalSolarLeadDraft` resta isolato e non viene generalizzato.

La corrispondenza dei parametri non è sufficientemente dimostrata per una allowlist generale di modifiche applicabili a Program arbitrari. **L'editor vero rimane bloccato**: non c'è serializzazione di un draft modificato, né test di diff di modifiche o roundtrip di packing. I dati `+227/0x04` e gli algoritmi restano immutati. Vedere `docs/android-offline-edit-preview.md` per limiti, minacce e condizioni di ripresa.

Verifiche locali: `gradlew.bat --offline testDebugUnitTest assembleDebug assembleDebugAndroidTest` **BUILD SUCCESSFUL**, 75 test JVM passati usando anche fixture private locali; test sintetici controllano framing, input invalidi, copia immutabile, confronto vuoto e reset con digest identico. Suite Python 153 test OK. Test Compose strumentale compilato ma **non eseguito**; nessuna nuova installazione o prova UI sul tablet, nessun MIDI o hardware. In CI le fixture private sono escluse e i test che le richiedono vengono saltati esplicitamente.

## Ricontrollo sul branch integrato — 2026-11-21

Il codice PC1X-018 era già presente nel branch integrato della PR #1; questa consegna è tracciata nella [PR #2](https://github.com/yamcha85/kurzweil-pc1x-research/pull/2), basata sul branch della PR #1. in questo passaggio ho verificato che resti coerente con il fail-closed previsto dopo il merge di `main` (base `ecf77dcd983eb4cd1b7de7ba7889acbe71ff6ff7`). `OfflineEditSession` mantiene snapshot privato e draft in memoria, confronto frame completo, reset byte-identico e nessuna API di mutazione/esportazione/trasmissione. L'API `undo()` restituisce `false`; nella UI `UNDO` e `RESET` sono disabilitati. L'input è accettato solo dopo il decoder frame, con massimo 1500 byte e gestione errori del parser. La UI di questa vista non è stata verificata separatamente sul tablet; il recente roundtrip SAF di PC1X-041 prova il picker e l'import/export del registro sintetico, non un Program importato né questa vista.

Verifiche rieseguite sul branch:

- Gradle `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --no-daemon --rerun-tasks`: **BUILD SUCCESSFUL**, 73 task eseguiti; 117 test JVM, 0 falliti, 0 errori, 32 skip.
- Suite Python completa dopo l'allineamento a main: **295 passed, 743 subtests passed**.
- APK debug e AndroidTest ricreati; hash e dimensioni aggiornati nel manifest.
- Nessuna prova MIDI/hardware, nessun file di Program reale importato e nessun frame modificato.

La build GitHub Actions storica del commit `5d48070` resta una prova dell'epoca del commit; non certifica i nuovi controlli locali né una modifica o roundtrip di Program reale.
