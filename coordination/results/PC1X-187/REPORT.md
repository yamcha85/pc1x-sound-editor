# PC1X-187 — Parametro su layer distinti nella ricetta v0.2

**Accettato in self-review, non indipendente.** La preview accetta lo stesso ID su layer differenti e rifiuta la stessa coppia ID/layer ripetuta; v0.1 continua a rifiutare ID ripetuti. Il rapporto diagnostico conserva entrambe le righe. Le verifiche sintetiche coprono associazione al layer, mismatch del frame senza attribuzione raw, duplicato e assenza di valore/hash nel rapporto. `canApply` resta falso.

Gate completo `python tools/run_task_checks.py --base 11dedceb652c5dfe5801006da74b3e880028293d` su `68f7164967d970b7925060f31ebbf057fd24c0a2`, albero pulito: **PASS 12/12**, Python **564 test, 2 skip**, Android `testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest` **PASS**. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-ljhg8o1z`. La suite contiene la nuova prova JVM e le regressioni v0.1. Nessuna CI, UI runtime, dispositivo, Program reale, installazione, MIDI/SysEx o prova fisica. Nessuna semantica, dominio o capacità di modifica è stata verificata o promossa; codec e allowlist invariati.

Il branch discende da una serie di consegne locali non ancora su origin/main; non è stato pubblicato. Prossimo passo: verificare e consolidare tale storia e le PR esistenti prima della pubblicazione, poi scegliere il prossimo gap funzionale senza riaprire i task sospesi.

Gate metadata su `2ebaa97ca65fd494881d7f5188647c429af78d4c`: **PASS 3/3**; full-suite e Android NOT RUN nel gate focused. Log `%LOCALAPPDATA%/Temp/pc1x-checks-uy98jwrl`.
