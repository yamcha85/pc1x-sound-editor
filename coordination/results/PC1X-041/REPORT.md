# PC1X-041 — gate regressioni e QA PR Android #1

Data: 2026-11-21

Branch: `codex/pc1x-android-integrated-review`

Allineamento: merge ordinario di `origin/main` al commit `ecf77dcd983eb4cd1b7de7ba7889acbe71ff6ff7`; merge Git locale senza conflitti. La mergeability calcolata da GitHub non è esposta dagli strumenti disponibili; PR non fusa.

PR: [#1](https://github.com/yamcha85/kurzweil-pc1x-research/pull/1) (draft; nessun merge)

Base sincronizzata prima delle modifiche: `8f38e3fba71b5d01de0df9a795a2857203941364`.

## Correzioni alle regressioni Python

1. `tests/test_coordination_queue.py`: la priorità intera `0` è accettata come P0; il controllo resta limitato a 0–3 e rifiuta valori non interi.
2. `tests/test_coordinator_queue.py`: i record task del coordinatore possono puntare a `coordinator-tasks/`, `coordinator-results/` o `reviews/`. Per task conclusi il test accetta un report nel result dir oppure una review coordinatore canonica esistente.
3. `tools/validate_pc1x_parameter_patch.py`: il CLI rifiuta JSON con profondità strutturale superiore a 32 prima del parsing ricorsivo, riportando `invalid_json` ed exit code 2. Le parentesi nelle stringhe non vengono conteggiate. Il validatore rimane dry-run e `can_apply=false`.

## Regressione UI individuata e correzione

Il triage del coordinatore C-PC1X-044 ha esaminato la CI su `ca5890390ce8836d4c419720ad4d0aa99a2031a8`: **11 test strumentati eseguiti, 1 fallito** in `TabletMainActivityTest.kt:85`. L'assertion richiedeva che `OFFLINE` fosse già nel viewport dopo la ricreazione dell'Activity, mentre la schermata SysEx era scrollata. L'artefatto GitHub `14707655604` conferma anche che il titolo Advanced e le tab si comprimevano in portrait.

Nel branch ho corretto entrambi i punti:

- `Pc1xApp.kt`: titolo e pulsante PROGRAMS hanno una riga propria; sotto 900 dp le cinque tab vengono disposte su due righe. Questo impedisce al titolo di essere schiacciato nella vista portrait.
- `TabletMainActivityTest.kt`: dopo la ricreazione porta lo stato OFFLINE nel viewport e controlla che ADVANCED CONTROL, ARPEGGIATOR e PROGRAMS siano visualizzati per intero.

La CI GitHub sul commit `bdc842eec9483a3698046532cf67ff7a75b0146e` ha completato con successo build, unit test, controlli queue/validator e le due suite Android emulator (`tablet-offline-ux`, `emulator-fake-lifecycle`). Dopo questa esecuzione ho corretto due fragilità nei test Compose trovate sul tablet. Sul commit aggiornato `ecf65afa72bfb347bbc91e5123910da693a2934c` GitHub non ha avviato i job: l'annotazione riporta pagamenti account non riusciti o limite di spesa da aumentare. Non è un errore di compilazione o di test.

## Verifiche

| Verifica | Esito |
|---|---|
| Test mirati coda/coordinatore/JSON | 22 passati |
| Suite Python completa con `PYTHONPATH=.local-test-deps` | 273 passati |
| Generatore catalogo `--check` | PASS |
| `git diff --check` e JSON della coda | PASS |
| Gradle `testDebugUnitTest assembleDebug assembleDebugAndroidTest` dopo le modifiche Android | PASS, build in 38 s |
| Test JVM Gradle | 117 test, 0 fallimenti, 0 errori, 32 skip |
| CI iniziale su emulatore Android 11 | 11 test, 1 fallito a `TabletMainActivityTest.kt:85`; il commit `bdc842e` ha poi superato tutta la CI |
| CI GitHub sul commit `bdc842e` | PASS: `build`, `unittest`, `validate`, `validate-queue`, `external-patch-conformance`, `tablet-offline-ux` ed `emulator-fake-lifecycle` |
| CI GitHub sul commit `ecf65af` | BLOCCATA prima degli step per problema di billing GitHub: pagamenti account non riusciti o spending limit da aumentare |
| `assembleDebugAndroidTest` aggiornato | PASS dopo le correzioni dei test Compose |
| Suite strumentata sul Lenovo TB370FU Android 15 | PASS: 25 test su 25. La prima esecuzione aveva individuato un selettore Compose ambiguo; la seconda ha trovato un test che assumeva archivio sintetico assente. Entrambi i test sono stati resi ripetibili; l'ultima esecuzione completa è verde |
| QA visiva tablet | Screenshot reali landscape/portrait del Program Browser, pagina SysEx/diff, archivio sintetico e Sound Design Brief raccolti in `screenshots/` |
| Installazione APK via ADB Wi-Fi | PASS: APK debug installato e avviato; installato anche APK AndroidTest per la suite sul Lenovo |
| File chooser SAF end-to-end | PASS sul Lenovo TB370FU Android 15: export con CreateDocument e reimport con OpenDocument del JSON di test; file selezionato tramite DocumentsUI |

## Verifica MIDI fisica supplementare — 2026-11-21

La sessione foreground sul Lenovo TB370FU è stata autorizzata in modalità **receive-only**. Android ha rilevato la CME Pro C2MIDI Pro e l'app ha mostrato `IN OK`, 1 porta MIDI IN disponibile e “MIDI reception ready”; l'app non ha aperto la porta TX durante la sessione read-only. Su più prove l'utente ha premuto tasti sulla PC1X, ma il log `PC1X-MIDI` non ha registrato messaggi RX.

Per verificare il percorso inverso, con autorizzazione esplicita dell'utente, ho aperto temporaneamente MIDI OUT via Android MIDI API e inviato:
- `90 3C 50` (Note On, canale 1, nota 60, velocity 80), tenuta 350 ms, poi `80 3C 00` (Note Off);
- la stessa nota tenuta 5 secondi, poi Note Off. L'utente ha confermato di averla sentita.
- test eco: `90 3C 40`, tenuta 200 ms, poi `80 3C 00`. Un ricevitore aperto sul MIDI IN della CME ha osservato **0 byte di ritorno**; l'utente ha confermato di aver sentito la nota.

Dopo lo scollegamento e ricollegamento dell'interfaccia, Android ha nuovamente enumerato la CME; la sessione receive-only è stata riaperta e le prove dei tasti PC1X non hanno comunque prodotto byte RX. Al termine la porta TX temporanea è stata chiusa; l'app PC1X Next è stata riportata alla sessione receive-only. Nessun SysEx o Program Change è stato inviato.

L'esito dimostra **MIDI OUT Android → CME → PC1X** con risposta udibile. **PC1X → CME → Android non è dimostrato**: nessun tasto PC1X è apparso in RX e il test eco non ha ricevuto dati. L'utente riferisce che il selettore fisico THRU/OUT sul retro della PC1X sembra guasto, non può essere spostato e la posizione attuale è sconosciuta. Perciò il selettore è un possibile limite del test RX, ma la causa non è isolata: la posizione non è stata osservata e restano possibili problemi del selettore, del percorso DIN di ritorno o della trasmissione/configurazione PC1X. L'eco assente non prova da solo un guasto del selettore.

La review visuale è basata sugli screenshot raccolti. La scheda PC1X-041 aggiornata su main esclude TalkBack e le verifiche con screen reader dall’ambito e dai gate su richiesta dell’utente; i controlli UI ordinari restano coperti.

## Artefatti

Gli APK debug e strumentazione restano locali e non sono committati; dimensioni e SHA-256 sono nel manifest.


## Roundtrip reale del picker SAF — 2026-11-21

Sul Lenovo TB370FU Android 15 ho eseguito nell’app `PARAMS` → `External JSON proposal` → `Save registry`, creato `pc1x-registry.json` in Download tramite il picker Android `CreateDocument`, poi `Open JSON` e selezionato lo stesso documento tramite `OpenDocument`. L’app ha confermato rispettivamente `Registry metadata saved locally` e `File loaded locally`. Il contenuto riletto è JSON valido con 56 parametri, 7.194 byte, SHA-256 `7263262bfe5d2031615244cb61248c98d395b825c565a785de29c6903bda8734`. La copia di verifica è conservata in `saf-roundtrip-export.json`; il file temporaneo nella cartella Download del tablet è stato rimosso dopo la prova. Nessun MIDI/SysEx è stato inviato e nessun Program è stato modificato.

TalkBack non è stato sottoposto a revisione: la scheda aggiornata del task lo esclude esplicitamente dall’ambito e l’utente ha confermato che non gli serve. L’accessibilità screen-reader non è quindi un gate pendente. Il servizio sul tablet è stato lasciato disattivato come prima della prova.

## Sostituzione della build CI con verifica locale — 2026-11-21

La CI GitHub sul commit sorgente `ecf65afa72bfb347bbc91e5123910da693a2934c` non è partita per il limite di billing/spesa. Per non lasciare la build in attesa di GitHub Actions, ho verificato localmente il branch aggiornato `codex/pc1x-android-integrated-review`, HEAD `9670a44567850675a187c524871d3b0c8e4d0e6f`, in un worktree isolato.

| Verifica locale sul worktree | Esito |
|---|---|
| `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --no-daemon` | PASS, Gradle 8.9 / JDK 21 |
| Test JVM Gradle | 117 totali, 0 fallimenti, 0 errori, 32 skip |
| APK debug | Creato, 9.354.890 byte, SHA-256 `98d066e95ce772bada85c8f16bccd93f5810387e7f01778651c85bc898862f86` |
| APK AndroidTest | Creato, 5.181.348 byte, SHA-256 `e68c3d730c5b2b7ef92e36e9d9dfc999337a34ad488cffaecf0e419927e7f57b` |
| Suite Python completa | PASS, 273 test, Python 3.12.14, `capstone 5.0.9`, `jsonschema 4.26.0` |
| `compileall -q viewer tools` | PASS |
| Suite esterna patch / catalog coverage / code queue / coordinator queue | PASS, rispettivamente 16 / 6 / 2 / 4 test |
| `git diff --check` | PASS |

La compilazione ha emesso solo warning già non bloccanti: API Android deprecate e librerie native non stripabili, che vengono incluse nell'APK. La build locale sostituisce la verifica build/test che GitHub Actions non ha avviato; non viene presentata come esecuzione Linux o emulator CI. I 25/25 test strumentati sul Lenovo TB370FU e la QA visiva restano quelli già registrati sopra; non ho reinstallato l'app né eseguito nuovi test sul tablet in questa build locale.

Il dispositivo ADB Wi-Fi risultava collegato durante il controllo, ma non è stato modificato. La build non invia MIDI o SysEx.

Esito aggiornato: regressioni Python corrette, suite Python completa verde e build Android locale riuscita sul nuovo head. Il problema di billing GitHub non è più un blocco tecnico per compilazione e unit test. Il roundtrip SAF è stato verificato; TalkBack è fuori ambito per la scheda aggiornata e per indicazione dell’utente. La PR #1 resta draft; nessun merge effettuato.


## Verifica finale sul merge a main — 2026-11-21

Dopo il merge di `origin/main` (`ecf77dcd983eb4cd1b7de7ba7889acbe71ff6ff7`), ho rieseguito la suite Python completa: **295 passed, 743 subtests passed**. Il generatore catalogo `--check`, `compileall` per `viewer`/`tools`, JSON validation e `git diff --check` sono PASS. Gradle `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --no-daemon` è PASS sul branch aggiornato (73 task up-to-date; gli APK restano identici agli hash nel manifest). L'integrazione a main aggiungeva schema e fixture sintetici; non ha modificato il codice Android.

La GitHub Actions sul vecchio head `b874867` è stata consultata: tutti e sette i check sono bloccati prima dell'esecuzione dal billing/spending limit, senza errori di test riportati. La mergeability GitHub non è esposta dal connettore; il merge locale di main è riuscito senza conflitti.

Esito PC1X-041: **submitted** per review del coordinatore. Il task non è accettato automaticamente e la PR #1 resta draft; nessun merge è stato eseguito.

## Riesecuzione PC1X-041 sul main aggiornato — 2026-11-21

Ho ripreso il task perché `main` era avanzato rispetto al controllo precedente e la queue pubblicata segnava ancora PC1X-041 come `in_progress`.

### Riallineamento e correzioni

- HEAD iniziale PR #1: `c6f254e0d38299c1f7f020b48b05791047458523`.
- HEAD di `main` acquisito prima del merge: `a9648cda227c80bfd4c22a1de8af5000c9e41773`.
- Merge ordinario creato sul branch esistente `codex/pc1x-android-integrated-review`: `c6a3b3a4dcb5a6e9bc5de0b3a30dd575e317ade9`. Nessun force push e nessuna modifica a `main`.
- L'unico conflitto era `coordination/queue.json`: ho conservato integralmente la versione più recente di `main`, inclusi i task PC1X-042/043/044 e le voci della coda coordinatore. I conflitti sul codice erano zero.
- Test delle priorità: `tests/test_coordinator_queue.py` ora accetta priorità intere 0–3; P0 resta 0. Non ho cambiato la priorità dei task.
- Percorsi coordinatore: il test ammette i result dir canonici `coordination/coordinator-results/` e `docs/sound-design`; per il secondo richiede almeno un Markdown non vuoto. Il controllo ha individuato l'artefatto previsto C-PC1X-052 `docs/sound-design/original-preset-001-aurora-lead.md`.
- Profondità JSON: il limite fail-closed di 32 livelli resta invariato. Il test CLI rifiuta un input annidato oltre il limite con exit 2 e `can_apply=false`; parentesi dentro una stringa non vengono confuse con nesting strutturale.

La sola modifica di codice aggiunta in questo riesame è il test della coda coordinatore. Commit: `7c37ca20479a49f2d77dadca4cac37e9613e4df8`.

### Verifiche ripetute

| Controllo sul codice consegnato | Esito |
|---|---|
| `python -m unittest discover -s tests -v` — Python 3.12.14, jsonschema 4.26.0, capstone 5.0.9 | 289 test passati, 0 fallimenti, 0 errori |
| `python -m unittest tests.test_external_patch_conformance -v` | 16/16 passati, inclusi JSON troppo profondo, JSON malformato, UTF-8 invalido e parentesi dentro stringhe |
| `python tools/generate_android_parameter_catalog.py --check` | PASS |
| `python -m compileall -q viewer tools` | PASS |
| `git diff --check` | PASS |
| `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --no-daemon` — Android SDK da `C:\Users\Giuseppe\AppData\Local\Android\Sdk`, Gradle 8.9 | BUILD SUCCESSFUL; 117 test JVM, 0 fallimenti/errori, 32 skip; 73 task up-to-date alla seconda build |
| Android instrumentation via ADB Wi-Fi | Lenovo TB370FU, Android 15/API 35: 25/25 test passati |

I test sul tablet hanno coperto browser, orientamento portrait/landscape, navigazione, ricerca e dettaglio layer nel catalogo, stato read-only, proposta JSON non valida e sessione sintetica offline. Il roundtrip SAF è stato ripetuto sul build aggiornato: `CreateDocument` ha salvato `pc1x-041-registry-verification.json` in Download; `OpenDocument` ha ricaricato lo stesso file e l'app ha mostrato `File loaded locally`. L'esportazione contiene 56 record, 7.194 byte, SHA-256 `7263262bfe5d2031615244cb61248c98d395b825c565a785de29c6903bda8734`. La copia locale è conservata in `saf-roundtrip-export.json`; il file temporaneo sul tablet è stato rimosso.

Screenshot aggiornati e log completi sono in `screenshots/` e `logs/`. Gli APK debug installati via ADB Wi-Fi sono conservati localmente, non nel repository; SHA-256: debug `98d066e95ce772bada85c8f16bccd93f5810387e7f01778651c85bc898862f86`, AndroidTest `e68c3d730c5b2b7ef92e36e9d9dfc999337a34ad488cffaecf0e419927e7f57b`.

### Verifica dei limiti di sicurezza

Il catalogo corrente dichiara 56 candidati e zero scrivibili; ogni record è `candidate_read_only`, `can_stage_edit=false`, `can_export_installable=false` e `can_transmit=false`. L'anteprima patch espone `canApply=false`; i test rifiutano i casi negativi. La sessione MIDI validata resta offline/receive-only: il cold start non apre porte, l'opt-in apre solo il percorso RX, il trasporto rifiuta `send()` con `receiveOnly=true` e la funzione SysEx di ricerca richiede una sessione TX che l'opt-in non può creare. I test di isolamento verificano che non venga aperta la porta Android MIDI usata per trasmettere verso il dispositivo.

In questa esecuzione non ho aperto sessioni MIDI, inviato messaggi MIDI/SysEx, modificato Program, usato firmware o fatto prove fisiche sulla PC1X. La UI osservata durante il roundtrip mostrava `OFFLINE` e `No MIDI interface`. La simulazione sintetica resta etichettata come offline e privata; non altera Program reali.

### Stato consegna

La PR #1 resta draft e senza merge, come richiesto dal protocollo. Dopo il push del branch, GitHub la riporta `open`, `draft=true`, `mergeable=true`; base `main` `a9648cda227c80bfd4c22a1de8af5000c9e41773` e head `22b60418f2c807758130037700f01365cc1f06ba` al momento del controllo.

GitHub Actions ha creato tutti e sette i check sul head `22b6041`, ma li ha conclusi `failure` prima di eseguire step: per ciascun job l'API restituisce `steps=[]`, un'annotazione e log non disponibili (404). Quindi non è un risultato di test rosso sul codice. Le verifiche locali complete e la strumentazione sul tablet sono verdi; il limite della CI remota resta esplicito per la review.

Il branch PR è stato aggiornato con il merge ordinario di `main`, le correzioni ai test e le evidenze. PC1X-041 passa a `submitted` per la review del coordinatore; non dichiaro `accepted` e non ho effettuato il merge.


## Chiusura richiesta dalla review del coordinatore — 2026-11-21

La review su `main` era positiva con riserva e richiedeva di integrare l'ultimo `main`, ripetere i controlli sul risultato e aggiornare il riferimento del task. Ho eseguito un merge Git ordinario di `origin/main` sul branch `codex/pc1x-android-integrated-review`: `main` era `a208f497df40d78135501810e2540d7438c862ae`; il merge commit locale risultante è `4bff7e08c51adeaa066e2ab55469cfac3c8d15e5`. Il merge non ha conflitti. Nessun commit è stato inviato su `main` e la PR non è stata fusa.

Sul risultato riallineato ho ripetuto: suite Python completa (289/289), suite di conformance JSON (16/16), generatore catalogo `--check`, `compileall -q viewer tools`, `git diff --check`, build/test Gradle (`BUILD SUCCESSFUL`; 117 test JVM, 0 fallimenti, 0 errori, 32 skip) e instrumentation ADB Wi-Fi sul Lenovo TB370FU (25/25). I log riproducibili di questa esecuzione sono nella cartella `logs/` con suffisso `-latest`. Gli APK risultano invariati rispetto agli hash documentati.

La PR #1 è ancora draft e non fusa. Il task resta `submitted`, non `accepted`: la decisione finale e l'eventuale merge spettano al coordinatore. Non sono state avviate sessioni MIDI, inviati MIDI/SysEx o fatte prove sulla PC1X in questa riesecuzione.


## Consolidamento su main — 2026-11-21

La PR #1 è stata integrata su `main` con merge commit `42f873b5e8a9b013ae10a1766299d1a5c42ecfb0`. Il task PC1X-041 resta `submitted` in attesa della review del coordinatore. Il checkout locale principale è stato portato allo stesso commit remoto.

Ho verificato che i branch remoti PC1X-009, 014, 015, 036, 037, 038 e `codex/pc1x-android-integrated-review` puntassero a commit già contenuti nella storia di `main`; non hanno PR aperte proprie. Gli altri branch di lavoro sono ancora necessari: PC1X-018 (base della PR #2), PC1X-042 (PR #3) e PC1X-043 (PR #4). La PR #2 è stata riallineata direttamente a `main` dopo il merge della #1.


## Consolidamento completo su main — 2026-11-21

Su richiesta dell'utente sono state integrate le quattro PR di consegna nell'ordine delle dipendenze: PR #1 / PC1X-041 (`42f873b5`), PR #2 / PC1X-018 (`1445a505`), PR #4 / PC1X-043 (`f7b7f7d`), PR #3 / PC1X-042 (`bf073e5`). Tutte risultano chiuse come merged; `main` è stato aggiornato nel checkout locale. La queue conserva gli stati `submitted` per le consegne in attesa della decisione di accettazione del coordinatore e ora indirizza a `main` i risultati consolidati.

Sull'insieme finale del codice Android/UI ho rieseguito la suite Python completa: **289/289 PASS**; generator check, compileall e `git diff --check`: PASS; Gradle `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest`: **BUILD SUCCESSFUL**, 117 test JVM (85 passati, 32 skip), 0 fallimenti/errori. I log finali sono `logs/final-main-python-suite.log` e `logs/final-main-gradle-build.log`. I controlli semantici PC1X-042 sono 16/16 passati con gli exit code CLI 0/1/2 già riportati nel relativo risultato.

Il codice di scrittura resta fail-closed: 0/56 parametri scrivibili. Nessun MIDI/SysEx è stato inviato e non sono state effettuate prove sulla PC1X durante il consolidamento.


## Pulizia branch completata — 2026-11-21

Controllo finale GitHub: l'unico branch remoto rimasto è `main` (HEAD prima di questo aggiornamento: `44d10f2f1d73af24d6d63286c1fa62b16900114a`); non ci sono PR aperte. Le PR #1–#4 sono tutte merged. Ho eliminato i branch remoti 009, 014, 015, 018, 036, 037, 038, 041-integration, 042 e 043: i rispettivi commit sono già raggiungibili dalla storia di `main`. Ho eliminato anche i branch locali duplicati e ripulito i riferimenti remoti locali obsoleti.

I checkout temporanei restano presenti come worktree detached su `main`; non li ho cancellati perché il worktree PC1X-018 contiene file locali di QA non tracciati, che ho preservato. Non sono branch attivi e non modificano il repository remoto.
