# PC1X-177 — Percorso esplicito con algorithm/block UNKNOWN

**Esito: accepted in self-review, non indipendente.** La navigazione del catalogo distingue ciò che è selezionabile da ciò che non è provato: Program identity e layer, `ALGORITHM UNKNOWN`, `BLOCK UNKNOWN`, categoria del catalogo e ID candidato.

## Consegna

- Task start `fcb4e21d0fa0504c5d7e39c2d583d618a8cca6d9`; claim `1a9a00f`; sorgente testata `511a8e930d1eb881b81c11b8b5b43956a9f6d5db`, branch locale `codex/pc1x-177-explicit-unknown-navigation`.
- Aggiunto un modello di presentazione privo di dipendenze Compose. Esso espone l’ID solo quando il candidato catalogato è selezionato, marca chiaramente la categoria come contesto del catalogo e rifiuta layer non positivi.
- Aggiornata la UI affinché categoria/filtro non sia scambiata per un blocco DSP. I nodi sintetici non sono mostrati o mappati ai 56 candidati; nessuna semantica, capability o scrittura è stata aggiunta.
- Il catalogo resta invariato: audit locale di 56 ID univoci e `writable_count=0`.

## Verifiche

- `ParameterCatalogBreadcrumbTest`: **4/4 PASS**; copre categoria e ID selezionati, nessuna selezione, input vuoti e layer non valido.
- `python tools/run_task_checks.py --base fcb4e21d0fa0504c5d7e39c2d583d618a8cca6d9`: **PASS 12/12**, scope full, `dirty=false`, sorgente testata `511a8e930d1eb881b81c11b8b5b43956a9f6d5db`; Python **550 test, 2 skip**.
- Gate Android **PASS** (`testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest`). La compilazione AndroidTest include le nuove asserzioni Compose; `adb devices -l` non ha mostrato emulatori o dispositivi, quindi la UI Compose non è stata eseguita.
- Log gate locale: `C:\Users\Giuseppe\AppData\Local\Temp\pc1x-checks-17uy2d_i`.

## Limiti

Il breadcrumb non prova identità del Program, algoritmo, blocco DSP, semantica, compatibilità, OS o scrivibilità PC1X. Nessun input privato, CI, installazione, MIDI/SysEx, audio o test fisico. Nessuna review indipendente. Branch non pubblicato; stato PR non verificato.
