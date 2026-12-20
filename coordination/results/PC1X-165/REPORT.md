# PC1X-165 — Parser sintetico e guardie del catalogo separati dalla UI

**Esito: `submitted`.** Estratti in componenti riutilizzabili, con test JVM su fixture interna al modulo, il parser del grafo sintetico delle dipendenze semantiche (via `StrictProposalJson`) e le guardie fail-closed del catalogo dei parametri. Nessuna modifica a UI, asset ordinari, catalogo dei 56 ID o contratto C-PC1X-060.

## Base e riferimenti

- Base di partenza `origin/main` `f864e8be3c8c8134ee165e94ac28c55f6de3bf14`.
- Branch `codex/pc1x-165`; commit di claim `72fdaee`; **SHA sorgente testato `7648066c1a124418b15eed3bbeedb229ea9f8cb7`**.
- Sorgente consultata: `codex/pc1x-054` (`ac0dacd`), review `coordination/reviews/PC1X-054.md`, `coordination/coordinator-results/C-PC1X-081/REPORT.md`, contratto `C-PC1X-060/semantic-dependencies.synthetic.json`. Non fusa: solo i componenti riutilizzabili.

## Modifiche (solo pacchetto `pc1x`, nessuna UI)

| File | Ruolo |
|---|---|
| `android/app/src/main/java/it/giuseppe/pc1xcontrol/pc1x/SyntheticDependencyContract.kt` | Nuovo. Validatore riutilizzabile del grafo sintetico; usa `StrictProposalJson` e dichiara esplicitamente di non essere il contratto dei parametri reali. Rinominato da `SemanticDependencyContract` (054) per non confonderlo col contratto reale. |
| `android/app/src/main/java/it/giuseppe/pc1xcontrol/pc1x/ParameterCatalogGuards.kt` | Nuovo. Guardie fail-closed del catalogo estratte dal parser: conteggi interi esatti, `scope=layer`, accesso read-only, capability `false`, `value_constraints` presenti e `null`, controlli documentali non editabili e senza valori. |
| `android/app/src/main/java/it/giuseppe/pc1xcontrol/pc1x/ParameterCatalog.kt` | `parse()` ora **delega** alle guardie estratte. Nessun ID, offset o dato modificato. |
| `android/app/src/test/resources/semantic-dependencies.synthetic.json` | Nuova fixture **dentro il modulo** (test resources), copiata byte-per-byte dal blob LF di C-PC1X-060. |
| `android/app/src/test/java/it/giuseppe/pc1xcontrol/pc1x/SyntheticDependencyContractTest.kt` | Nuovo. Carica la fixture dal classpath (nessun `../../coordination`), 7 test. |
| `android/app/src/test/java/it/giuseppe/pc1xcontrol/pc1x/ParameterCatalogTest.kt` | Aggiunto `capabilityMetadataRequiresExactJsonTypes` (9 mutazioni negative). |

Invarianti mantenuti (punto 2 della scheda): ID univoci e limitati a `synthetic.*`, riferimenti esistenti, assenza di cicli, domini tipizzati coerenti, scenari solo `blocked`, `editable=false`, controllo esatto dei tipi. Negativi conservati: OS/tipo/policy incoerenti, duplicati, riferimento mancante, ciclo, editing/capability vera, dominio numerico duplicato, JSON non strict (chiavi duplicate, input in coda, numero non finito).

Caso positivo: la fixture C-PC1X-060 valida 7 nodi, tutti `unknown`, `editable=false`, 7 nodi visibili.

## Vincoli rispettati

- `ParameterCatalogPanel.kt` e gli altri file UI **non toccati** (`git diff` vuoto). Nessun nodo `synthetic.*` nella UI, nessun mapping verso i 56 ID reali, nessun nuovo algoritmo/categoria.
- Asset ordinari dell'app e `android/app/src/main/assets/parameter_catalog.json` invariati; contratto C-PC1X-060 invariato.
- Fixture e test dentro `android/app/src/test`, caricati dal classpath: nessuna dipendenza dal layout del checkout.
- Nessun APK o fixture privata committata (`android/app/build/**` è gitignored).
- Nessun conflitto con UI o semantica del contratto: non è stato necessario fermarsi.

## Verifiche realmente eseguite

Ambiente: `JAVA_HOME=C:\Program Files\Android\Android Studio\jbr`, `ANDROID_HOME/ANDROID_SDK_ROOT=%LOCALAPPDATA%\Android\Sdk`. Python: venv `%LOCALAPPDATA%\Pc1xResearch\PC1X-062\venv` (3.12, capstone+jsonschema).

1. Pre-check mirato (iterazione, prima del commit): `.\gradlew.bat :app:testDebugUnitTest --tests ...ParameterCatalogTest --tests ...SyntheticDependencyContractTest --offline --no-daemon` → BUILD SUCCESSFUL; `ParameterCatalogTest` 5/5, `SyntheticDependencyContractTest` 7/7, 0 failure/error.
2. **Gate obbligatorio completo** su `7648066`: `python tools/run_task_checks.py` (scope `full`, dirty=false) → **PASS 12/12**, log `%LOCALAPPDATA%/Temp/pc1x-checks-p6af19_t`.
   - `python-tests`: PASS, 512 passati, 2 saltati.
   - `android`: PASS (`:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --offline`), 157 test JVM, 32 saltati, 0 failure/error. `assembleDebugAndroidTest` è compilazione, **non esecuzione**.
   - Tutti gli altri controlli (catalog, catalog-contract, coverage, dependencies, promotion, rx-*) PASS.

## Nuova convenzione newline/hash (punto 5)

Il file system usa `core.autocrlf=true`: i blob Git sono LF, il working tree CRLF. **Tutti gli hash e le dimensioni del manifest sono calcolati sul contenuto blob Git (newline LF)**, senza conversioni non dichiarate.

## Limiti e skip

- Nessuna esecuzione su emulatore, dispositivo reale, MIDI, audio o hardware (non richiesta).
- Nessuna esecuzione dei test Compose/strumentali (compilati da `assembleDebugAndroidTest`, non eseguiti).
- CI non eseguita (non disponibile). Il gate è locale.
- PC1X-054 resta `blocked`: questo task non completa la navigazione reale né la UI sintetica, che non sono oggetto della scheda.

## Pubblicazione

Claim `72fdaee` e sorgente `7648066` su `origin/codex/pc1x-165`. Nessun push su `main`, nessun force-push.
