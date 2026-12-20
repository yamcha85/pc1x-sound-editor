# PC1X-164 — Ispezione Android dei factory OS 1.01

**GO per la review del coordinatore: ispezione offline in sola lettura verificata su emulatore.** Il task non è accettato dall'esecutore.

L'ispettore esistente apre i rapporti v2 factory OS 1.01 senza un codec o pannello parallelo. Le due identità factory sono fail-closed: OS, formato e SHA-256 dell'immagine devono coincidere con la coppia pinned 1.01 oppure 2.02; anche un hash pinned rietichettato come Form 1 viene rifiutato. I contesti dei campi devono restare coerenti con il Program. Sui factory 1.01 sono ammessi soltanto riferimenti `raw` e predizioni/istruzione `UNKNOWN`; non vengono ereditate predizioni OS 2.02, lookup modellati o etichette PC2. Form 1, contesti UNKNOWN e regressione OS 2.02 restano coperti.

L'header distingue **Primary compatto OS 1.01** da **Primary compatto OS 2.02**, insieme a modello, OS e provenienza dichiarata. Nessuna capability, modifica, allowlist, navigazione performance, operazione MIDI o serializer è stata aggiunta o cambiata.

## Verifiche eseguite

| Controllo | Esito |
| --- | --- |
| Integrità degli input PC1X-161 | SHA-256 e dimensioni verificati prima dell'uso e nuovamente dopo la prova: Solar Lead 102.821 byte `db760861…cc754`; Piano & Strings 102.810 byte `cc11ade9…f069`; Warm Grand 77.213 byte `01524b61…6e55`. Hash completi nel manifest. |
| JVM mirato | `.\gradlew.bat testDebugUnitTest --tests "it.giuseppe.pc1xcontrol.pc1x.SoundInspectionDecoderTest"`: **19/19 PASS**. Coperti 1.01, 2.02, Form 1/UNKNOWN, hash errato, identità rietichettate anche nei contesti, riferimenti non raw, predizioni/istruzione 1.01 conosciute e conservazione dopo errore/annullamento. |
| Gate applicativo pre-merge | `python tools/run_task_checks.py` su `7657c91a0540d79bc1ad2a00ea91fd52acd0230f`: **PASS 12/12**. Python 501 passati e 2 saltati su 503 raccolti; 149 risultati JVM, 32 skip, zero failure/error; `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest` riusciti. La build AndroidTest non è contata come esecuzione. |
| Gate finale dopo sincronizzazione | Stesso comando su `2d967196de18793f6413832981e4b3079c7a47ae`, dopo il merge di `origin/main`: **PASS 12/12**. Python 506 passati e 2 saltati su 508 raccolti; 149 risultati JVM, 32 skip, zero failure/error e tutti i target Android riusciti. Il diff `7657c91..2d96719 -- android` è vuoto: le prove Compose/SAF e il gate finale riguardano gli stessi sorgenti applicativi. |
| Compose eseguito | `run-compose.ps1` sul sorgente `7657c91`, Pixel Tablet AVD isolato `PC1X-143-Tablet`, Android 15/API 35: **OK (4 tests)** per `SoundInspectionPanelTest` e `SoundInspectionNavigationTest`. Include il nuovo caso 1.01 e le regressioni Form 1/2.02, header, 18 campi, raw/UNKNOWN e ritorno dalla schermata. |
| SAF reale su emulatore | `run-saf.ps1` sul sorgente `7657c91`, uscita 0: aperti uno alla volta tramite picker Android tutti e tre i JSON locali. Navigati **4 + 4 + 3 = 11 layer**; per ogni layer la UI è stata confrontata con i 18 valori raw del documento, con tutti i riferimenti raw `PC1X-160` e con le ragioni UNKNOWN di LFO1, FUN1 e istruzione. Assenti le sezioni di riferimenti modellati/PC2. |
| Annullamento e ritorno | Dopo Warm Grand, l'annullamento del picker ha conservato Program e layer 3; **Parametri** ha riportato alla schermata precedente. Screenshot reali ed esiti in `emulator-summary.json`, tutti `local_only`. |

Gli artefatti PC1X-047 `REPORT.md` e `parameter-gap-inventory.json`, rigenerati automaticamente dal gate, sono stati ripristinati e non fanno parte della consegna.

## Limiti e non eseguiti

- Nei fixture Git sono presenti soltanto dati sintetici. I tre rapporti reali, script/output di collaudo, APK e sette screenshot restano locali; nessun dato proprietario è stato copiato in Git.
- Nessun tablet o altro dispositivo fisico, installazione fisica, MIDI/TX, audio o acquisizione hardware è stato usato. Nessuna CI remota è stata eseguita o attestata.
- Gli skip Python/JVM sono quelli riportati dal gate; nessun test Compose o prova SAF richiesta è stato saltato. Il primo avvio del wrapper SAF è stato ripetuto dopo aver corretto la sola gestione PowerShell dell'output ADB su stderr; il run finale registrato è PASS.
- La provenienza resta dichiarata dai rapporti e l'ispezione non dimostra semantica runtime, editing o compatibilità hardware oltre il perimetro pinned.
