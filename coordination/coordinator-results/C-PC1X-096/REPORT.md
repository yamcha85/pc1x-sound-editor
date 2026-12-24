# C-PC1X-096 — Consolidamento Git e riconciliazione PR 90

**Esito: integrazione verificata in self-review, non indipendente.** Il merge `d149adb2f08e338cadda92af6a78fcffeab0bf6f` conserva entrambi i genitori: la storia locale `71c38227c3c38597b198ce0780e43f384ae73991` e la correzione della PR #90 `e2296d1bb76618946d2c16c62150005acc800151`. La storia locale è stata pubblicata preventivamente sul branch `codex/pc1x-190-planner-dsp-advisory`, senza force-push.

La collisione PC1X-168 conserva il report/manifest attivi locali e copia quelli originali PR sotto `coordination/results/PC1X-168-pr90-original/`, con indicazione esplicita che il manifest storico si riferisce ai percorsi e allo SHA originale. La review PR e il suo manifest sono conservati. Il planner PC1X-190 resta quello locale; lo strumento CLI della PR mantiene il replay verificato e la correzione per input non validi. Entrambi gli strumenti condividono una sola tabella dei margini e la funzione di limite; un algoritmo non coperto torna unknown. I dati interni non verificati non vengono attribuiti al corpus factory.

## Verifiche

- Scansione euristica di **351 blob storici** nuovi rispetto a main: nessun percorso con estensioni di dump/firmware/audio/chiavi, nessun blob con NUL, chiave privata/token riconoscibile o sequenza hex/base64 lunga secondo i controlli eseguiti. È uno screening, non una garanzia assoluta sull'intero contenuto. I file grezzi privati restano local-only.
- Verificati **101/101** riferimenti Git non di coordinamento nei manifest contro il relativo `tested_source_commit`; dei riferimenti che differiscono da HEAD, **53/53** corrispondono per hash e lunghezza a blob presenti nella storia, controllo che da solo non attesta il percorso o il commit.
- Test mirati `tests.test_dsp_observed_domain`, `tests.test_dsp_published_advisory`, `tests.test_sound_feasibility`, `tests.test_inspect_dsp_domain`: **31/31 PASS**; inclusi replay del corpus locale hash-pinned, 203 combinazioni, input errati, provenienza e confronto dei due strumenti.
- Gate completo `python tools/run_task_checks.py --base 71c38227c3c38597b198ce0780e43f384ae73991`: **PASS 12/12** su `d149adb2f08e338cadda92af6a78fcffeab0bf6f`, albero pulito; Python **581 test, 2 skip**; Android `testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest` **PASS**. Log `%LOCALAPPDATA%/Temp/pc1x-checks-g4h942q3`.

L'integrazione non promuove capability né dimostra compatibilità o scrivibilità PC1X. Nessun dispositivo, MIDI/SysEx, installazione, audio o emulatore usato. Stato PR e CI vanno ricontrollati sul commit pubblicato; non equiparare questa self-review a revisione indipendente.

Gate metadata su `4f4eefe71b9cc1aae305efd384135a27bc59fe11`: PASS 3/3; full suite e Android NOT RUN nel gate focused. Log `%LOCALAPPDATA%/Temp/pc1x-checks-eyn7ij75`.
